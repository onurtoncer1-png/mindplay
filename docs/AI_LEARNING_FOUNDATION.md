# MINDPLAY AI Learning Foundation

Status: implementation baseline / not yet connected to a model provider
Date: 2026-12-29

## Product objective

Turn MINDPLAY from a browser-based learning-game prototype into a learning product that can generate structured, reviewable learning experiences and adapt the next activity to demonstrated learner performance.

The existing v0.8 experience remains the visual and interaction baseline. Existing XP, rank, avatar, costume, badge and topic-world concepts are preserved unless a later product decision explicitly changes them.

## Current verified baseline

- The public repository is `onurtoncer1-png/mindplay`; default branch is `main`.
- The app shell assembles a gzip/base64 payload from 17 text chunks in `payload-v2/`.
- The release workflow checks payload length, decompresses the application, verifies required markers and checks key assets and the web manifest.
- The current product documentation describes ten sample mini-games, rule-based recommendations and locally stored profile/progress.
- Piko is currently a character with authored contextual messages, not an LLM assistant.
- There is no connected authentication, server database, cross-device sync, live multiplayer, or AI game-generation service in this repository.
- The `browser_agent.py` file is an experimental script, not a production integration. It contains incomplete provider branches and should not be used as a live runtime.

## Proposed architecture

1. **Client (existing PWA):** topic selection, game play, answer feedback, learner-facing explanations and progress views.
2. **Application API:** authenticated, rate-limited endpoints; never expose provider credentials in browser code.
3. **Learning orchestration:** validate a topic and learner context, request a structured activity, validate the response against a strict schema, and store a versioned activity.
4. **Content quality gate:** require learning objective, age/level suitability, answer key, explanation, source references where factual claims need support, and a review status. Reject malformed or unsupported output.
5. **Learner model:** store topic-level evidence (attempts, correctness, hints, response time where appropriate, confidence only when explicitly collected). Do not infer sensitive traits.
6. **Adaptive selector:** use transparent, deterministic rules initially. Increase or decrease difficulty only from observed performance; retain a reason for each recommendation.
7. **Evaluation:** fixed test set for factuality, answer-key consistency, schema validity, difficulty calibration, accessibility and mobile interaction. Model self-evaluation is not sufficient evidence.

## First narrow vertical slice

Build one complete flow before adding multiple agents or providers:

- Learner chooses a topic and level.
- Server generates one short activity (5 questions) in a typed JSON contract.
- Server validates required fields and answer indexes.
- Client renders the activity using the existing game interaction pattern.
- Results update a topic-specific learner record.
- The next activity recommendation includes a plain-language reason.
- A deterministic fallback activity is used if generation fails or the provider is unavailable.

## API contract (initial proposal)

`POST /api/learning/activities`

Request:
- `topic_id`: allow-listed topic identifier
- `level`: allow-listed difficulty level
- `learner_context`: minimal topic-specific progress summary
- `locale`: initially `tr-TR`

Response:
- `activity_id`, `version`, `topic_id`, `level`
- `learning_objective`
- `questions[]`: prompt, 2–4 choices, correct index, explanation
- `source_references[]`: title, URL, access date, evidence note
- `review_status`: generated / reviewed / rejected

The browser must not send secrets or trust client-supplied answer keys for scoring. Server-side validation and scoring are required before real user accounts or competitive rankings are introduced.

## Security and privacy requirements

- Provider keys stay in server-side environment secrets; never commit keys or place them in client JavaScript.
- Enforce authentication, authorization, rate limits, request-size limits and per-user cost ceilings before enabling public generation.
- Treat learner input and retrieved material as untrusted data, not instructions.
- Avoid collecting unnecessary personal data. Keep learner profiles private by default.
- Do not store raw prompts or full learner conversations unless there is a documented need and retention policy.
- Add audit events for generation, review, scoring and administrative changes without logging secrets.
- Preserve existing local progress and provide an explicit migration path before changing the storage model.
- Do not deploy a new backend or incur paid provider usage without an approved provider, budget and secret configuration.

## Release gates

A feature is not considered complete until:
1. schema and malformed-input tests pass;
2. factual and answer-key evaluation cases pass;
3. failure and provider-timeout fallback works;
4. mobile Safari interaction is checked;
5. no secret is present in the client bundle or repository history;
6. accessibility and reduced-motion behavior are checked;
7. preview deployment is verified;
8. production release is separately approved.

## Explicit non-goals for this foundation

- No automatic production deployment.
- No paid model call.
- No database schema mutation.
- No real user data migration.
- No claim that generated educational content is factually correct without evidence and review.


## Implementation checkpoint — 2026-12-29

The first provider-free learning-engine slice now exists on the feature branch:

- `learning_engine/engine.py` contains an allow-listed space topic with beginner, intermediate and advanced fallback question sets.
- It validates the shape and answer indexes of a five-question activity.
- It scores submitted answer indexes against the server-owned answer key.
- It recommends the next level using explicit 80% / 40% thresholds and returns a human-readable reason.
- `tests/test_learning_engine.py` covers fallback generation, invalid topic/level, schema validation, scoring, invalid answers and adaptation thresholds.
- The malformed legacy `.github/workflows/main.yml` was replaced with a minimal Python 3.11 test workflow. It no longer installs unrelated agent frameworks or tries to run a missing `src/main.py`.

This is a deterministic fallback/library, not yet a hosted API and not AI generation. No model provider is connected, no API credentials are present, and no paid calls are made. Next implementation step is to expose this contract through a small authenticated server endpoint and connect a provider only after a provider and spending limit are approved.


## Provider-neutral orchestration checkpoint — 2026-12-30

A provider adapter boundary has been added in `learning_engine/service.py`:

- `ActivityProvider` defines the small interface a future model adapter must implement.
- `create_activity(..., provider=None)` stays provider-free by default and uses the deterministic question bank.
- When a provider is explicitly injected by a future server, its output is validated and converted to the typed `Activity` object before use.
- Provider exceptions or malformed output fall back to the deterministic activity bank.
- Invalid topic/level requests remain errors rather than being silently converted into a fallback.
- Tests cover no-provider operation, valid provider output, provider timeout, malformed output, and invalid requests.

This is an adapter seam and fallback orchestration, not an API endpoint, hosted service, connected model, or AI generation. No provider credentials, external calls, database changes, or paid usage were introduced. Next work requiring an explicit product decision: select the authentication/session approach and hosting boundary for an authenticated endpoint. A model provider and spending cap must be approved separately before any live model adapter is connected.
