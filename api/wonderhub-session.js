const WINDOW_MS = 60_000;
const MAX_REQUESTS = 12;
const requestBuckets = new Map();

function send(res, status, body) {
  res.setHeader("Cache-Control", "no-store, max-age=0");
  res.setHeader("Pragma", "no-cache");
  return res.status(status).json(body);
}

module.exports = async function wonderHubSession(req, res) {
  const origin = req.headers.origin || "";
  const allowedOrigins = (process.env.WONDERHUB_ALLOWED_ORIGINS || "")
    .split(",").map((value) => value.trim()).filter(Boolean);

  const requestHost = req.headers.host || "";
  const sameOrigin = requestHost ? origin === `https://${requestHost}` : false;
  if (!origin || (!sameOrigin && !allowedOrigins.includes(origin))) {
    return send(res, 403, { error: "This website is not allowed to start a WonderHub session." });
  }

  res.setHeader("Access-Control-Allow-Origin", origin);
  res.setHeader("Vary", "Origin");
  res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Accept, Content-Type");

  if (req.method === "OPTIONS") return res.status(204).end();
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST, OPTIONS");
    return send(res, 405, { error: "Method not allowed." });
  }

  const apiKey = process.env.ELEVENLABS_API_KEY;
  const agentId = process.env.WONDERHUB_AGENT_ID;
  if (!apiKey || !agentId || !allowedOrigins.length) {
    return send(res, 503, { error: "WonderHub's secure assistant is not configured yet." });
  }

  const forwarded = req.headers["x-forwarded-for"];
  const clientKey = typeof forwarded === "string" ? forwarded.split(",")[0].trim() : "unknown";
  const now = Date.now();
  const bucket = requestBuckets.get(clientKey);
  if (bucket && now - bucket.startedAt < WINDOW_MS && bucket.count >= MAX_REQUESTS) {
    return send(res, 429, { error: "Please wait a moment before starting another session." });
  }
  if (!bucket || now - bucket.startedAt >= WINDOW_MS) {
    requestBuckets.set(clientKey, { startedAt: now, count: 1 });
  } else {
    bucket.count += 1;
  }
  if (requestBuckets.size > 5000) {
    for (const [key, value] of requestBuckets) {
      if (now - value.startedAt >= WINDOW_MS) requestBuckets.delete(key);
    }
  }

  try {
    const mode = req.body?.mode === "voice" ? "voice" : "chat";
    const endpoint = mode === "voice"
      ? "https://api.elevenlabs.io/v1/convai/conversation/token"
      : "https://api.elevenlabs.io/v1/convai/conversation/get_signed_url";
    const url = new URL(endpoint);
    url.searchParams.set("agent_id", agentId);
    const upstream = await fetch(url, {
      method: "GET",
      headers: { "xi-api-key": apiKey, "Accept": "application/json" }
    });
    const result = await upstream.json().catch(() => ({}));
    if (!upstream.ok) {
      console.warn("ElevenLabs session credential request failed", { mode, status: upstream.status });
      return send(res, 502, {
        error: "The assistant service could not create a secure session. Please try again later.",
        upstreamStatus: upstream.status
      });
    }
    if (mode === "voice" && typeof result.token === "string") {
      return send(res, 200, { conversationToken: result.token });
    }
    if (mode === "chat" && typeof result.signed_url === "string") {
      return send(res, 200, { signedUrl: result.signed_url });
    }
    return send(res, 502, { error: "The assistant service returned an invalid session credential." });
  } catch {
    return send(res, 502, { error: "The assistant service is temporarily unavailable." });
  }
};