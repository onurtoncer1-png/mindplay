MINDPLAY v0.8 — ATLAS OF CURIOSITY

A responsive, animated browser prototype for a personalised learning-game platform.

VISUAL SYSTEM
- Deep-space academy atmosphere with animated stars and luminous glass panels.
- Original illustrated observatory / portal hero scene.
- Clickable 8-world constellation atlas with orbital rings, glowing planets and animated nodes.
- Piko, an original inline-SVG guide character with contextual authored tips (not an AI chatbot).
- Responsive desktop/mobile navigation, transitions, hover states and reduced-motion support.

PRODUCT FEATURES
- Interest and hobby onboarding; user-set learning style and weekly goal.
- Custom illustrated avatar; no profile-photo upload.
- Rule-based recommendations from selected interests and hobbies.
- Ten playable topic mini-games: astronomy, psychology, history, science, mathematics, technology, art, nature, sport and supply/demand economics.
- XP, MINDPLAY rank ladder, unlockable fictional period-inspired costumes and badge collection.
- Up to three wearable badges pinned to the avatar.
- Weekly discovery challenge, sample weekly/monthly leaderboard and mock friend challenge code.
- Export progress as JSON; reset demo data.

INSTALL / RUN
- For a quick test, open mindplay-v0.8-preview.html (single HTML; images embedded).
- For the full PWA build, host this folder on HTTPS. The manifest and service worker support installation/offline shell in compatible browsers.
- On iPhone Safari, open the hosted HTTPS page, use Share, then Add to Home Screen.

DATA / PRIVACY
- Profile, avatar, XP and game progress are kept in localStorage on this browser/device.
- No analytics, remote account, cloud database or user tracking is connected.
- The JSON export action lets a user download their local progress.

PROTOTYPE LIMITS
- This is a front-end prototype, not a native iOS/Android application or App Store submission package.
- There is no real authentication, backend, cross-device sync, live multiplayer, friend graph, moderation or server leaderboard.
- League competitors and scores are clearly illustrative/demo data. Friend invitation codes are mock codes only.
- Piko uses authored static messages; no LLM is connected.
- Recommendation logic is rule-based, not an AI recommender.
- AI-generated game creation is not connected. Educational content is an initial authored sample set and requires editorial review before public launch.
- Costume references remain fictional and neutral; no real national flags, religious or political symbols, or identity-group stereotypes are used.

DATA COMPATIBILITY
The existing localStorage key `mindplay_v06_state` is intentionally preserved so progress from earlier v0.6/v0.7 iterations in the same browser origin can remain available.
