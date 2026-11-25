# social-post-drafter

A local-first command-line tool that drafts social-media posts for authors and
small businesses. It talks to any OpenAI-compatible endpoint (Ollama by default)
and respects platform character limits, logging every draft to a CSV file.

Built and maintained by **Asdale Dynamics, LLC** (Indiana) — beginner-friendly
AI education, books, guides, and practical tools for authors and small
businesses. See dylanasdale.github.io and *The Massive AI Manual*.

## Features

- Draft posts for X/Twitter, Bluesky, Threads, Mastodon, LinkedIn, Facebook,
  Instagram, TikTok, and Reddit, each with its own character limit.
- Configurable OpenAI-compatible endpoint (default: Ollama at
  `http://localhost:11434/v1`) and model.
- Warns when a draft exceeds the platform's character limit.
- Append-only CSV log of every draft (timestamp, platform, topic, tone, length,
  text).
- No API keys required; runs fully offline against a local LLM endpoint.

## Install

```bash
pip install .
```

Or, for editable development:

```bash
pip install -e .
```

## Quick start

Make sure an OpenAI-compatible endpoint is running (Ollama defaults to
`http://localhost:11434/v1`), then:

```bash
social-post-drafter draft --topic "my new AI book launch" --platform x --tone friendly
```

List supported platforms and their limits:

```bash
social-post-drafter platforms
```

Show the resolved configuration:

```bash
social-post-drafter config
```

### Options

`draft` accepts `--topic` (required), `--platform` (required), `--tone`
(default `friendly`), `--endpoint`, `--model`, and `--log`.

## Configuration

Create `~/.config/social-post-drafter/config.toml`:

```toml
[drafter]
endpoint = "http://localhost:11434/v1"
model = "llama3.2"
temperature = 0.7
max_tokens = 500
log_path = "/home/you/.local/share/social-post-drafter/posts.csv"
```

Environment variables override the config file:
`SOCIAL_POST_DRAFT_ENDPOINT`, `SOCIAL_POST_DRAFT_MODEL`,
`SOCIAL_POST_DRAFT_CONFIG` (path to a config TOML file).

## Platform limits

| Platform | Limit |
|----------|-------|
| X / Twitter | 280 |
| Bluesky | 300 |
| Threads | 500 |
| Mastodon | 500 |
| LinkedIn | 3000 |
| Facebook | 2000 |
| Instagram | 2200 |
| TikTok | 2200 |
| Reddit | 40000 |

Drafts that exceed the limit are still emitted but flagged with a warning on
stderr.

## Testing

Tests use a local mock endpoint — no network, no API keys:

```bash
python3 -m unittest discover -s tests
```

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## About

This tool is published by Asdale Dynamics, LLC, founded by Dylan Asdale, a
registered nurse turned AI author. Plain English, step by step, never
condescending — AI explained like a friend would.
