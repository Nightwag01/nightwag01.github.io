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
