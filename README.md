# social-post-drafter

A friendly, local-first command-line tool that helps authors and small businesses
draft social-media posts. It talks to any OpenAI-compatible endpoint (Ollama by
default) and respects each platform's character limits, saving every draft to a
CSV file so you can review or reuse them later.

Built and maintained by **Asdale Dynamics, LLC** (Indiana) — beginner-friendly
AI education, books, guides, and practical tools for authors and small
businesses. See [dylanasdale.github.io](https://dylanasdale.github.io) and *The
Massive AI Manual*.

## Why this tool?

Writing social-media posts takes time and mental energy. This tool lets you:

- **Describe what you want to post about** in plain English
- **Pick your platform** (X, Bluesky, LinkedIn, etc.) — it knows the character
  limits so you don't have to
- **Get a draft instantly** from a local LLM (no API keys, no cloud, no
  tracking)
- **Keep a history** of every draft in a CSV file you can open in Excel,
  LibreOffice, or any spreadsheet app

It's designed to be simple, private, and completely under your control.

## Features

- **9 platforms supported** — X/Twitter, Bluesky, Threads, Mastodon, LinkedIn,
  Facebook, Instagram, TikTok, Reddit — each with its correct character limit
- **Works with any OpenAI-compatible endpoint** — Ollama (default), LM Studio,
  vLLM, or any other local server
- **No API keys, no accounts, no network required** — runs entirely on your
  machine
- **Append-only CSV log** — every draft saved with timestamp, platform, topic,
  tone, character count, and the text itself
- **Beginner-friendly** — clear commands, helpful output, sensible defaults

## Quick install

```bash
# From this directory
pip install -e .

# Or from a release (when available)
pip install social-post-drafter
```

> **Tip:** If you get a "externally-managed-environment" error, try
> `pip install -e . --break-system-packages` or use a virtual environment:
> `python -m venv .venv && .venv/bin/pip install -e .`

## Quick start

1. **Make sure you have an OpenAI-compatible endpoint running.**

   If you use [Ollama](https://ollama.com/) (recommended for beginners):
   ```bash
   ollama serve
   # In another terminal:
   ollama pull llama3.2
   ```
   The default endpoint `http://localhost:11434/v1` works out of the box.

2. **Create a starter config (optional but recommended):**
   ```bash
   social-post-drafter config init
   ```
   This creates `~/.config/social-post-drafter/config.toml` with commented
   examples you can tweak.

3. **Draft your first post:**
   ```bash
   social-post-drafter draft \
     --topic "my new AI book launch" \
     --platform x \
     --tone friendly
   ```

   You'll see the draft printed to your terminal. If it's over the platform's
   character limit, you'll get a friendly warning on stderr (the draft still
   prints — you decide what to do with it).

4. **See your draft history:**
   ```bash
   social-post-drafter log
   ```
   Shows the last 10 drafts. Use `--limit 20` to see more.

## Commands at a glance

| Command | What it does |
|---------|--------------|
| `draft` | Write a new post (main command) |
| `platforms` | List all supported platforms and their limits |
| `config` | Show your current configuration |
| `config init` | Create a starter config file with comments |
| `log` | View recent drafts from the CSV log |

## Draft command options

```bash
social-post-drafter draft --topic "YOUR TOPIC" --platform PLATFORM [OPTIONS]
```

**Required:**
- `--topic` — What the post is about (e.g., "launching my new book")
- `--platform` — Where you'll post it (x, bluesky, linkedin, etc.)

**Optional:**
- `--tone` — Writing tone (default: `friendly`). Try `professional`,
  `casual`, `enthusiastic`, `educational`, or anything you like.
- `--endpoint` — Override the LLM endpoint (default: from config)
- `--model` — Override the model name (default: from config)
- `--log` — Override the CSV log path (default: from config)
- `--max-chars` — Override the platform's character limit (useful for
  threads or custom limits)

## Configuration

The tool looks for a config file at `~/.config/social-post-drafter/config.toml`.
Run `social-post-drafter config init` to create one with commented examples.

You can also use environment variables (these override the config file):

- `SOCIAL_POST_DRAFT_ENDPOINT` — LLM endpoint URL
- `SOCIAL_POST_DRAFT_MODEL` — Model name
- `SOCIAL_POST_DRAFT_CONFIG` — Path to a custom config TOML file

Example `config.toml`:

```toml
[drafter]
# Your OpenAI-compatible endpoint (Ollama default)
endpoint = "http://localhost:11434/v1"

# Model name (must be pulled in Ollama first: `ollama pull llama3.2`)
model = "llama3.2"

# Creativity: 0.0 = focused, 1.0 = creative
temperature = 0.7

# Max tokens in the response
max_tokens = 500

# Where to save the CSV log
log_path = "~/.local/share/social-post-drafter/posts.csv"
```

## Platform limits

| Platform | Limit | Notes |
|----------|-------|-------|
| X / Twitter | 280 | |
| Bluesky | 300 | |
| Threads | 500 | |
| Mastodon | 500 | Most instances use 500 |
| LinkedIn | 3000 | |
| Facebook | 2000 | Practical limit for readability |
| Instagram | 2200 | Caption limit |
| TikTok | 2200 | Caption limit |
| Reddit | 40000 | Very generous |

> **Note:** Limits are the platform's *hard* limits. For readability, you
> might want to stay well under them. Use `--max-chars` to set your own
> preferred limit.

Drafts exceeding the limit are still printed but flagged with a warning on
stderr. You decide whether to edit, post as a thread, or save for another
platform.

## Viewing your draft history

```bash
# Last 10 drafts (default)
social-post-drafter log

# Last 20 drafts
social-post-drafter log --limit 20

# Show full text (no truncation)
social-post-drafter log --full

# Filter by platform
social-post-drafter log --platform x
```

The log is a standard CSV file — open it in any spreadsheet app for filtering,
sorting, or analysis.

## Testing

Tests use a local mock endpoint — no network, no API keys, no external
dependencies:

```bash
python3 -m unittest discover -s tests
```

All 16 tests should pass in under 3 seconds.

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See [LICENSE](LICENSE).

## About Asdale Dynamics

This tool is published by **Asdale Dynamics, LLC**, founded by Dylan Asdale, a
registered nurse turned AI author. The mission: explain AI in plain English,
step by step, never condescending — like a friend would.

Dylan's book *The Massive AI Manual* and hub site
[dylanasdale.github.io](https://dylanasdale.github.io) cover AI tools, agents,
local LLMs, free AI coding, GitHub, automation, privacy, and practical tools
for authors, small businesses, and everyday life.

**LLC focus areas:**
- Beginner-friendly AI education, books, and guides
- Open-source apps and templates: prompt tools, local-LLM utilities, agent
  skills
- Small-business and author tools: KDP/book publishing, marketing, reselling
- Accessible life-admin helpers: paperwork organizers, budgeting,
  low-energy productivity (ADHD-friendly)
- Healthcare-worker AI aids (education only, never medical advice)
- Fun extras: gaming (FFXIV) and chess tools

---

*Built with care for the community. If you find it useful, consider checking
out The Massive AI Manual or sharing the tool with a fellow author or small
business owner.*