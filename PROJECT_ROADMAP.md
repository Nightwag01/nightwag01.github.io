# WonderHub — World Platform Roadmap

## Product direction

Evolve the existing WonderHub website into a welcoming, useful digital place for people everywhere. Keep the current experience and grow it in safe, understandable steps instead of replacing it with an unrelated redesign.

**Audience:** Everyone — children, teenagers, adults, families, learners and creators.
**First priority:** Improve the website and build the WonderHub/JARVIS assistant together.
**Guiding idea:** Useful to humanity; accessible across devices, abilities, languages, ages and levels of internet access.

## Product principles

1. **Useful before flashy.** Each new feature should help people learn, create, solve a problem, connect with useful knowledge or make a positive contribution.
2. **Safe for mixed ages.** Use age-appropriate guidance and clear boundaries. Do not add public direct messaging, open stranger-to-child contact, or unnecessary collection of age or identity data.
3. **Privacy by design.** Collect the minimum data needed. Explain what is stored and where. Never put API keys or other secrets in browser code or a public repository.
4. **Accessible worldwide.** Build mobile-first, support keyboard and screen-reader use, respect reduced-motion settings, keep pages lightweight, and prepare the interface for localization and right-to-left languages.
5. **Human control.** The assistant may explain, search, teach and guide. Any action that changes a user's device, files, accounts or external services must require clear permission first. Provide an obvious stop/cancel path.
6. **Honest capabilities.** Clearly distinguish working features, prototypes, and features that need a server or connected service.

## Existing foundation

The current static site already includes:
- Home dashboard and activity discovery
- Games and quizzes
- Learning cards and hobbies
- Creator Studio with browser-local drafts and saved creations
- Goals, progress and kindness challenges
- Light/dark theme, responsive layout and basic accessibility support

Current limitations verified during project inspection:
- Personal data is stored in local browser storage and is not synced between devices.
- There are no user accounts, cloud database, or AI chat service.
- No WonderHub ElevenLabs agent is currently configured in the connected workspace.
- The separate Windows companion is being developed on its own branch and must not be overwritten by website work.

## Target experience

### WonderHub website
- **WonderLearn:** accessible mini-lessons, practical skills and curiosity-led learning.
- **WonderPlay:** safe games, puzzles and creative challenges.
- **WonderCreate:** writing, art, projects and idea tools.
- **WonderLife:** goals, hobbies, wellbeing basics and everyday problem-solving.
- **KindWorld:** kindness, volunteering ideas and positive community action.
- **WonderHub Guide:** a conversational guide that helps visitors discover features and learn safely.

### WonderHub / JARVIS assistant
- Text and voice interaction across the website, with a path to the Windows companion.
- Friendly, clear, respectful responses suitable for a broad audience.
- Multilingual support planned from the start; launch languages and quality must be tested rather than assumed.
- Explicit user approval before device control, file changes, purchases, messages, account changes or other consequential actions.
- Emergency stop/cancel behavior for any future computer-control capability.

## Technical direction

1. Keep the website deployable as a static GitHub Pages front end where practical.
2. Integrate ElevenLabs through its supported client/widget or SDK flow only after an agent is designed and created.
3. Keep ElevenLabs credentials and privileged operations on a trusted server-side service. Never expose API keys in HTML, JavaScript, commits, or public configuration.
4. Use short-lived, narrowly scoped client credentials/tokens where the chosen ElevenLabs integration supports them.
5. Add a small backend only for capabilities that genuinely need it, such as secure voice-session provisioning, account sync or AI service calls.
6. Keep the Windows companion isolated from the public website and preserve its separate development branch.

## Milestones

### Milestone 1 — Safe foundation
- Preserve the current website and its existing behavior.
- Establish this roadmap and a separate feature branch.
- Agree the WonderHub Guide's scope, voice, languages and boundaries before creating the ElevenLabs agent.
- Define the secure server-side integration boundary.

### Milestone 2 — Website experience
- Improve the home experience and navigation so the main areas are easy to discover.
- Add an accessible WonderHub Guide entry point and clear voice/text interaction states.
- Make loading, offline, permission and error states understandable.
- Test desktop and mobile layouts, keyboard navigation and reduced motion.

### Milestone 3 — ElevenLabs voice
- Create and configure the WonderHub agent after its requirements are confirmed.
- Connect it through a secure session/token flow; no secret keys in the client.
- Test pronunciation, interruptions, latency, multilingual behavior and safe responses.

### Milestone 4 — Shared progress, optional accounts
- Only introduce accounts and cloud sync if they provide clear value.
- Minimize personal data, document retention and deletion behavior, and add guardian-aware protections where needed.
- Keep the current local-only experience available where possible.

### Milestone 5 — Quality and release
- Test accessibility, performance, privacy, security and mobile compatibility.
- Verify GitHub Pages deployment from the intended branch.
- Review the changes before any merge to main or production release.

## Working rules

- Website work happens on `feature/wonderhub-world-platform`.
- Keep `main` and the existing `feature/jarvis-windows-companion` branch intact.
- Do not deploy, merge, or change the live site without a separate explicit instruction.
- Inspect files before editing and verify every change.
- Do not commit credentials, tokens, private user data or local environment files.
- Report what is implemented, what is tested, and what remains unfinished.
