import { Conversation } from "https://esm.sh/@elevenlabs/client@1.38.0?bundle";

(() => {
  "use strict";
  const launch = document.getElementById("assistantOpen");
  if (!launch) return;

  const style = document.createElement("style");
  style.textContent = `
    .wh-chat-panel{position:fixed;right:24px;bottom:88px;z-index:1000;width:min(390px,calc(100vw - 28px));height:min(620px,calc(100dvh - 115px));display:flex;flex-direction:column;background:var(--card,#fff);color:var(--text,#20233a);border:1px solid var(--line,#e6e7ef);border-radius:20px;box-shadow:0 18px 60px #17152b30;overflow:hidden}
    .wh-chat-panel[hidden]{display:none}
    .wh-chat-head{display:flex;align-items:center;justify-content:space-between;padding:15px 16px;background:#191b38;color:#fff}
    .wh-chat-head strong{font-size:15px}.wh-chat-head small{display:block;margin-top:3px;color:#c9c7e8;font-size:11px}
    .wh-chat-close{border:0;background:transparent;color:#fff;font-size:23px;cursor:pointer}
    .wh-chat-intro{padding:12px 15px;background:#f7f5ff;color:#554c83;font-size:11px;line-height:1.5}
    .wh-chat-actions{display:flex;gap:8px;padding:12px 14px;border-bottom:1px solid var(--line,#e6e7ef)}
    .wh-chat-actions button,.wh-chat-send{border:0;border-radius:10px;padding:10px 12px;background:#7657ff;color:white;font-weight:700;cursor:pointer}
    .wh-chat-actions button.secondary{background:#e9e5ff;color:#5140a2}
    .wh-chat-actions button:disabled,.wh-chat-send:disabled{opacity:.55;cursor:not-allowed}
    .wh-chat-status{padding:8px 14px;color:#686b80;font-size:11px;min-height:30px}
    .wh-chat-messages{flex:1;overflow:auto;padding:12px 14px;display:flex;flex-direction:column;gap:9px}
    .wh-chat-msg{max-width:88%;padding:10px 12px;border-radius:14px;font-size:13px;line-height:1.5;white-space:pre-wrap;overflow-wrap:anywhere}
    .wh-chat-msg.user{align-self:flex-end;background:#eeeaff;color:#493b9b}
    .wh-chat-msg.agent{align-self:flex-start;background:#f1f2f7;color:#25263b}
    .wh-chat-form{display:flex;gap:8px;padding:12px 14px;border-top:1px solid var(--line,#e6e7ef)}
    .wh-chat-form input{min-width:0;flex:1;border:1px solid #dfe0ea;border-radius:10px;padding:11px;background:var(--card,#fff);color:var(--text,#20233a)}
    .wh-chat-privacy{padding:0 14px 12px;color:#85879a;font-size:10px;line-height:1.4}
    @media(max-width:520px){.wh-chat-panel{right:10px;bottom:78px;width:calc(100vw - 20px);height:min(650px,calc(100dvh - 90px))}}
  `;
  document.head.append(style);

  const panel = document.createElement("section");
  panel.className = "wh-chat-panel";
  panel.hidden = true;
  panel.setAttribute("aria-label", "WonderHub Guide chat");
  panel.innerHTML = `
    <header class="wh-chat-head"><div><strong>✦ WonderHub Guide</strong><small>Your friendly learning companion</small></div><button class="wh-chat-close" type="button" aria-label="Close chat">×</button></header>
    <div class="wh-chat-intro">Choose text chat or voice. Voice will ask your browser for microphone permission before it starts.</div>
    <div class="wh-chat-actions"><button type="button" data-mode="chat" class="secondary">Start text chat</button><button type="button" data-mode="voice">Start voice</button><button type="button" data-end hidden>End</button></div>
    <div class="wh-chat-status" role="status" aria-live="polite">Not connected yet.</div>
    <div class="wh-chat-messages" aria-live="polite"><div class="wh-chat-msg agent">Hi! I'm WonderHub Guide. Start a text or voice session and ask me anything about learning, creativity, or exploring WonderHub.</div></div>
    <form class="wh-chat-form"><input type="text" maxlength="1000" placeholder="Write a message…" aria-label="Message WonderHub" disabled><button class="wh-chat-send" type="submit" disabled>Send</button></form>
    <div class="wh-chat-privacy">Messages are processed by ElevenLabs. Don't share passwords, addresses, school details, or other private information.</div>
  `;
  document.body.append(panel);

  const status = panel.querySelector(".wh-chat-status");
  const messages = panel.querySelector(".wh-chat-messages");
  const form = panel.querySelector("form");
  const input = form.querySelector("input");
  const send = form.querySelector("button");
  const modeButtons = [...panel.querySelectorAll("[data-mode]")];
  const endButton = panel.querySelector("[data-end]");
  let conversation = null;
  let busy = false;

  function setStatus(value) { status.textContent = value; }
  function addMessage(role, value) {
    const text = typeof value === "string" ? value : "";
    if (!text.trim()) return;
    const item = document.createElement("div");
    item.className = "wh-chat-msg " + (role === "user" ? "user" : "agent");
    item.textContent = text;
    messages.append(item);
    messages.scrollTop = messages.scrollHeight;
  }
  function setConnected(connected) {
    input.disabled = !connected;
    send.disabled = !connected;
    endButton.hidden = !connected;
    modeButtons.forEach(button => { button.hidden = connected; });
  }
  function extractText(payload) {
    if (typeof payload === "string") return payload;
    return payload?.message || payload?.text || payload?.text_response || "";
  }
  async function getCredential(mode) {
    const endpoint = document.querySelector('meta[name="wonderhub-session-endpoint"]')?.content || "/api/wonderhub-session";
    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Accept": "application/json", "Content-Type": "application/json" },
      body: JSON.stringify({ mode })
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || "WonderHub could not create a secure session.");
    return data;
  }
  async function start(mode) {
    if (busy || conversation) return;
    busy = true;
    modeButtons.forEach(button => { button.disabled = true; });
    setStatus(mode === "voice" ? "Preparing voice… your browser may ask for microphone access." : "Connecting text chat…");
    try {
      const data = await getCredential(mode);
      const callbacks = {
        onConnect: () => { setStatus(mode === "voice" ? "Voice connected. You can speak or type." : "Text chat connected. Send your first message."); setConnected(true); },
        onDisconnect: () => { conversation = null; setConnected(false); setStatus("Conversation ended."); },
        onMessage: payload => {
          const text = extractText(payload);
          const source = String(payload?.source || payload?.role || "").toLowerCase();
          addMessage(source.includes("user") ? "user" : "agent", text);
        },
        onError: error => { setStatus(error?.message || String(error || "The conversation encountered an error.")); }
      };
      if (mode === "voice") {
        if (!data.conversationToken) throw new Error("The secure voice token was not returned.");
        conversation = await Conversation.startSession({ conversationToken: data.conversationToken, ...callbacks });
      } else {
        if (!data.signedUrl) throw new Error("The secure chat URL was not returned.");
        conversation = await Conversation.startSession({ signedUrl: data.signedUrl, textOnly: true, ...callbacks });
      }
      setConnected(true);
      input.focus();
    } catch (error) {
      conversation = null;
      setConnected(false);
      setStatus(error?.message || "Could not connect to WonderHub. Please try again.");
    } finally {
      busy = false;
      modeButtons.forEach(button => { button.disabled = false; });
    }
  }
  async function end() {
    const active = conversation;
    conversation = null;
    setConnected(false);
    if (active) {
      try { await active.endSession(); } catch {}
    }
    setStatus("Conversation ended.");
  }

  launch.addEventListener("click", () => {
    panel.hidden = !panel.hidden;
    if (!panel.hidden) panel.querySelector(".wh-chat-close").focus();
  });
  panel.querySelector(".wh-chat-close").addEventListener("click", async () => {
    await end();
    panel.hidden = true;
  });
  modeButtons.forEach(button => button.addEventListener("click", () => start(button.dataset.mode)));
  endButton.addEventListener("click", end);
  form.addEventListener("submit", event => {
    event.preventDefault();
    const value = input.value.trim();
    if (!value || !conversation) return;
    try {
      conversation.sendUserMessage(value);
      addMessage("user", value);
      input.value = "";
    } catch (error) {
      setStatus(error?.message || "Your message could not be sent.");
    }
  });
})();