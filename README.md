# WonderHub ✨

A responsive all-in-one space to play, learn, create, explore hobbies and build positive habits.

## What's included
- Responsive dashboard and searchable activity discovery
- Quick quiz, memory-match and word-scramble games
- Learning cards, hobby ideas and daily inspiration
- Creator Studio with saved creations and automatic draft recovery on the same browser
- Goal tracker, progress dashboard and kindness challenges
- Light/dark theme, display-name settings and local streak tracking
- Keyboard focus styles, reduced-motion support and mobile navigation

## Publish on GitHub Pages
In the repository, open **Settings → Pages** and choose **Deploy from a branch**, branch **main**, folder **/(root)**. The public site is https://nightwag01.github.io.

## Storage and privacy
This is a static front-end website. Goals, scores, display name, saved writing and unfinished drafts are stored in the visitor's browser. They are not synced between devices and can be erased when browser data is cleared. There are no user accounts, public profiles, chat, location tracking or cloud database. Do not enter sensitive personal information.

## Files
- index.html — page structure and content
- style.css — responsive design and accessibility styles
- app.js — navigation, games and local interactions

## WonderHub Guide status

The `assistant.js` file adds an early, local-only guide preview. It can explain the existing site sections and offer basic learning, creativity, planning and privacy tips. The preview does **not** connect to a live AI model, microphone, or ElevenLabs agent, and chat messages are not saved.

The live assistant is planned to use an ElevenLabs Conversational AI agent. The website must obtain a short-lived session credential from a trusted backend; never place an ElevenLabs API key in browser JavaScript or commit one to GitHub. Voice should remain unavailable until that secure integration is implemented and tested.

Development work for the world platform is on `feature/wonderhub-world-platform`. The existing `main` branch and Windows companion branch remain separate.


## Live WonderHub Guide integration

The secure assistant is served through an authenticated ElevenLabs agent and a Vercel serverless endpoint:

- `api/wonderhub-session.js` requests a short-lived signed conversation URL from ElevenLabs. The API key and agent ID are read only from server-side environment variables.
- The browser calls `POST /api/wonderhub-session`; it never receives the ElevenLabs API key.
- The endpoint checks the request origin against `WONDERHUB_ALLOWED_ORIGINS`, returns no-store responses, and applies a best-effort per-instance request limit.
- The ElevenLabs agent requires signed sessions and allows the official site origin. Voice recording is disabled; audio deletion is enabled and transcript retention is configured for 30 days.
- The official ElevenLabs widget provides text and voice interaction after the user clicks Ask WonderHub and grants microphone permission if they choose voice.

### Required Vercel environment variables

Set these as encrypted/sensitive server-side variables (never in browser code):

- `ELEVENLABS_API_KEY` — an ElevenLabs API key with Conversational AI access.
- `WONDERHUB_AGENT_ID` — the WonderHub Guide agent ID.
- `WONDERHUB_ALLOWED_ORIGINS` — comma-separated exact origins, initially `https://nightwag01.github.io`.

The website can remain on GitHub Pages; the session endpoint is hosted separately at `https://wonderhub-secure-assistant-api.vercel.app/api/wonderhub-session`. The `wonderhub-session-endpoint` meta tag in `index.html` points to this Vercel function. The function allows only `https://nightwag01.github.io` via `WONDERHUB_ALLOWED_ORIGINS`. GitHub Pages alone cannot run the server-side function. Add the missing `ELEVENLABS_API_KEY` as a sensitive Vercel environment variable before expecting the live assistant to connect.

The endpoint's in-memory rate limit is best-effort per serverless instance, not a global abuse-prevention system. Add a shared rate limiter (for example, a managed KV store) and monitor usage before a broad public launch. The browser-origin check is an additional browser control, not user authentication.

### Privacy notice

Conversations are processed by ElevenLabs. Voice recording is disabled and audio deletion is enabled. Text transcripts may be retained for up to 30 days under the current agent settings. Visitors should not submit passwords, precise addresses, school details, financial information or other sensitive personal data. Children should use the assistant with a trusted adult.
