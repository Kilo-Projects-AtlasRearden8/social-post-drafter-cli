# STATUS

social-post-drafter CLI — version 0.1.0

## What was built

A local-first Python CLI that drafts social-media posts for authors and small
businesses against any OpenAI-compatible endpoint (Ollama default), with
platform character limits and an append-only CSV log.

Package: `social_post_drafter`
- `cli.py` — argparse CLI with subcommands:
  - `draft` — generate a post (options: `--topic`, `--platform`, `--tone`,
    `--endpoint`, `--model`, `--log`, `--max-chars`)
  - `platforms` — list supported platforms and limits (`-v` for descriptions)
  - `config` — show resolved config; `config init` creates starter TOML
  - `log` — view recent drafts from CSV (`--limit`, `--full`, `--platform`,
    `--log-file`)
- `config.py` — TOML config + environment overrides, defaults for Ollama
- `client.py` — stdlib (`urllib`) OpenAI-compatible `/chat/completions` client
- `drafter.py` — prompt building, drafting, over-limit detection
- `platforms.py` — per-platform character limits (X 280, Bluesky 300, Threads
  500, Mastodon 500, LinkedIn 3000, Facebook 2000, Instagram 2200, TikTok 2200,
  Reddit 40000)
- `log.py` — append-only CSV log with header

Entry point: `social-post-drafter` (console script via pyproject.toml).

## How to run

```bash
pip install -e .              # or pip install .
social-post-drafter platforms
social-post-drafter config
social-post-drafter config init
social-post-drafter draft --topic "my AI book launch" --platform x --tone friendly
social-post-drafter log
```

Drafts exceeding the platform limit print a friendly warning to stderr and are
still emitted and logged. No API keys required.

## Verification

- `pip install -e .` succeeds (setuptools backend, no network deps)
- `python3 -m unittest discover -s tests`: 23 tests, all OK
  - mock OpenAI-compatible endpoint (localhost only), no network, no keys
  - client: happy path, unreachable endpoint → DrafterError, malformed response → DrafterError
  - drafter: over-limit flag, within-limit, unknown platform
  - platforms: limits, normalization, sorted names, verbose descriptions
  - log: header + rows, append mode
  - CLI: platforms, config show, config init, draft + CSV log, over-limit
    warning, `--max-chars` override, log command with filtering and limits
- CLI error path verified: unreachable endpoint exits 1 with a clean message
- Manual smoke test: all subcommands work, help text is beginner-friendly

## Known gaps

- No truncation of over-limit drafts (warning only); caller edits manually
- No retry/backoff on transient endpoint failures
- Config file location only; no config-writing command beyond `config init`
- Tests run under `python3 -m unittest discover -s tests`; no pytest configured
- `.venv` is gitignored and not committed
- No `--dry-run` flag to preview without logging (could be added)
- No `models` subcommand to list available models from endpoint

## Credits and license

Built by Asdale Dynamics, LLC. MIT license. Copyright (c) 2026 Asdale
Dynamics, LLC. Committed as `db426aa` on branch `master`, local only — no
remote, no push, no publish.