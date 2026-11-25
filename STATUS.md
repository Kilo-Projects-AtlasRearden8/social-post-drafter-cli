# STATUS

social-post-drafter CLI — initial release.

## What was built

A local-first Python CLI that drafts social-media posts for authors and small
businesses against any OpenAI-compatible endpoint (Ollama default), with
platform character limits and an append-only CSV log.

Package: `social_post_drafter`
- `cli.py` — argparse CLI: `draft`, `platforms`, `config`
- `config.py` — TOML config + environment overrides, defaults for Ollama
- `client.py` — stdlib (`urllib`) OpenAI-compatible `/chat/completions` client
- `drafter.py` — prompt building, drafting, over-limit detection
- `platforms.py` — per-platform character limits (X 280, Bluesky 300, Threads 500,
  Mastodon 500, LinkedIn 3000, Facebook 2000, Instagram 2200, TikTok 2200, Reddit 40000)
- `log.py` — append-only CSV log with header

Entry point: `social-post-drafter` (console script via pyproject.toml).

## How to run

```bash
pip install -e .              # or pip install .
social-post-drafter platforms
social-post-drafter config
social-post-drafter draft --topic "my AI book launch" --platform x --tone friendly
```

Drafts exceeding the platform limit print a warning to stderr and are still
emitted and logged. No API keys required.

## Verification

- `pip install -e .` succeeds (setuptools backend, no network deps)
- `python3 -m unittest discover -s tests`: 16 tests, all OK
  - mock OpenAI-compatible endpoint (localhost only), no network, no keys
  - client: happy path, unreachable endpoint -> DrafterError, malformed response -> DrafterError
  - drafter: over-limit flag, within-limit, unknown platform
  - platforms: limits, normalization, sorted names
  - log: header + rows, append mode
  - CLI: platforms, config, draft + CSV log, over-limit warning on stderr
- CLI error path verified: unreachable endpoint exits 1 with a clean message

## Known gaps

- No truncation of over-limit drafts (warning only); caller edits manually
- No retry/backoff on transient endpoint failures
- Config file location only; no config-writing command
- Tests run under `python3 -m unittest discover -s tests`; no pytest configured
- `.venv` is gitignored and not committed

## Credits and license

Built by Asdale Dynamics, LLC. MIT license. Copyright (c) 2026 Asdale
Dynamics, LLC. Committed as `1f5fb2b` on branch `master`, local only — no
remote, no push, no publish.
