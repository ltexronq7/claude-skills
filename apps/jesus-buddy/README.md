# Jesus Buddy — Bring It to the Word

A single-page PWA for small groups: bring a real-life situation and get NKJV-anchored
biblical guidance, read the full KJV Bible offline, and rally around one shared weekly
verse. Static frontend + two Netlify serverless functions calling the Claude API.

## Features

- **Bring It** — POSTs the situation to `/api/guidance`, which asks Claude
  (`claude-sonnet-4-6`) for a structured 5-layer biblical application (anchor verse,
  named framework, original-language note, supporting verses, warnings, action steps,
  Cross/Gospel/prayer, and a sendable group text). Falls back to an **offline topical
  mode** (28 topics, keyword-scored against the bundled KJV) when the network or API
  is unavailable.
- **The Word** — full KJV (66 books, bundled `kjv.json`, ~4.4 MB) with book/chapter
  navigation, cached by the service worker for fully offline reading.
- **This Week** — one shared rally verse per group, stored in Netlify Blobs;
  setting it is optionally gated by a `WEEKLY_VERSE_PASSCODE` and rate-limited.

Hardening already in place: per-IP fixed-window rate limits (Netlify Blobs), prompt-
injection guardrails in both system prompts, server-side response-shape validation,
CSP + security headers in `netlify.toml`, HTML-escaping of all model output.

## Deploy (Netlify)

1. Create a Netlify site from this directory (`apps/jesus-buddy` as the base;
   `netlify.toml` sets publish `.` and functions `netlify/functions`).
2. Set environment variables:
   - `ANTHROPIC_API_KEY` — required for `/api/guidance` and setting the weekly verse.
   - `WEEKLY_VERSE_PASSCODE` — optional; when set, changing the weekly verse requires it.
3. Deploy. Everything else (Blobs stores, rate limiting) provisions automatically.

## Local development

```bash
npm install
node dev/serve.mjs        # serves the app on http://localhost:8123 with stubbed /api endpoints
node dev/smoke.mjs        # Playwright smoke test (9 checks: guidance, Bible nav, weekly, offline fallback, SW)
```

The dev server stubs `/api/guidance` and `/api/weekly` with shape-identical fixtures so
the full online rendering path can be exercised without an API key. For the real
functions locally, use `netlify dev` with `ANTHROPIC_API_KEY` set.
