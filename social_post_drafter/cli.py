"""Command-line interface for the social post drafter."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from .client import DrafterError, OpenAICompatibleClient
from .config import Config, DEFAULT_ENDPOINT, DEFAULT_MODEL, DEFAULT_TEMPERATURE, DEFAULT_MAX_TOKENS, DEFAULT_LOG_PATH
from .drafter import draft, known_platforms
from .log import append
from .platforms import limit_for


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="social-post-drafter",
        description=(
            "Draft social-media posts with a local-first, OpenAI-compatible "
            "LLM endpoint (default Ollama). No API keys, no cloud, no tracking."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  social-post-drafter draft --topic 'my book launch' --platform x\n"
            "  social-post-drafter draft --topic 'tips for authors' --platform linkedin --tone professional\n"
            "  social-post-drafter config init\n"
            "  social-post-drafter log --limit 5\n"
            "\n"
            "See https://github.com/AsdaleDynamics/social-post-drafter for more info."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version="social-post-drafter 0.1.0",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # draft subcommand
    p_draft = sub.add_parser(
        "draft",
        help="Draft a post for a platform",
        description="Generate a social-media post draft using your local LLM.",
    )
    p_draft.add_argument("--topic", required=True, help="What the post is about (e.g., 'my new book launch')")
    p_draft.add_argument("--platform", required=True, help="Target platform (x, bluesky, linkedin, etc.)")
    p_draft.add_argument("--tone", default="friendly", help="Writing tone (default: friendly)")
    p_draft.add_argument("--endpoint", help="LLM endpoint URL (overrides config)")
    p_draft.add_argument("--model", help="Model name (overrides config)")
    p_draft.add_argument("--log", help="CSV log path (overrides config)")
    p_draft.add_argument(
        "--max-chars",
        type=int,
        help="Override the platform's character limit (useful for threads or custom limits)",
    )

    # platforms subcommand
    p_platforms = sub.add_parser(
        "platforms",
        help="List supported platforms and their character limits",
        description="Show all supported platforms with their character limits.",
    )
    p_platforms.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show platform descriptions",
    )

    # config subcommand
    p_config = sub.add_parser(
        "config",
        help="Show or create configuration",
        description="Display resolved configuration or create a starter config file.",
    )
    config_sub = p_config.add_subparsers(dest="config_action", required=False)
    config_sub.add_parser("show", help="Show resolved configuration (default)")
    p_config_init = config_sub.add_parser(
        "init",
        help="Create a starter config file at ~/.config/social-post-drafter/config.toml",
        description="Create a starter configuration file with commented examples.",
    )
    p_config_init.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing config file",
    )

    # log subcommand
    p_log = sub.add_parser(
        "log",
        help="View recent drafts from the CSV log",
        description="Show recent draft entries from the CSV log file.",
    )
    p_log.add_argument(
        "--limit", "-n",
        type=int,
        default=10,
        help="Number of recent entries to show (default: 10)",
    )
    p_log.add_argument(
        "--full",
        action="store_true",
        help="Show full text without truncation",
    )
    p_log.add_argument(
        "--platform",
        help="Filter by platform (e.g., x, linkedin)",
    )
    p_log.add_argument(
        "--log-file",
        help="Path to CSV log file (overrides config)",
    )

    return parser


def cmd_platforms(args) -> int:
    platforms = known_platforms()
    if args.verbose:
        descriptions = {
            "x": "X (formerly Twitter) — short, punchy posts",
            "twitter": "X (formerly Twitter) — short, punchy posts",
            "bluesky": "Bluesky — decentralized microblogging",
            "threads": "Threads — Meta's conversation app",
            "mastodon": "Mastodon — federated microblogging (most instances 500 chars)",
            "linkedin": "LinkedIn — professional networking, longer posts",
            "facebook": "Facebook — social network, moderate length",
            "instagram": "Instagram — photo/video captions",
            "tiktok": "TikTok — short video captions",
            "reddit": "Reddit — community discussions, very long posts allowed",
        }
        print("Platform           Limit  Description")
        print("------------------ ------ ----------------------------------------")
        for name in platforms:
            limit = limit_for(name)
            desc = descriptions.get(name, "")
            print(f"{name:18} {limit:6}  {desc}")
    else:
        print("Platform           Limit")
        print("------------------ ------")
        for name in platforms:
            print(f"{name:18} {limit_for(name):6}")
    return 0


def cmd_config(args) -> int:
    if args.config_action == "init":
        return cmd_config_init(args)
    # default: show
    cfg = Config.load()
    print("Resolved configuration:")
    print(f"  endpoint:     {cfg.endpoint}")
    print(f"  model:        {cfg.model}")
    print(f"  temperature:  {cfg.temperature}")
    print(f"  max_tokens:   {cfg.max_tokens}")
    print(f"  log_path:     {cfg.log_path}")
    print()
    print("Config file: ~/.config/social-post-drafter/config.toml")
    print("Run 'social-post-drafter config init' to create/edit it.")
    return 0


def cmd_config_init(args) -> int:
    config_dir = Path.home() / ".config" / "social-post-drafter"
    config_file = config_dir / "config.toml"

    if config_file.exists() and not args.force:
        print(f"Config file already exists: {config_file}")
        print("Use --force to overwrite, or edit the file manually.")
        return 1

    config_dir.mkdir(parents=True, exist_ok=True)

    content = f"""# social-post-drafter configuration
# See https://github.com/AsdaleDynamics/social-post-drafter for docs

[drafter]
# Your OpenAI-compatible endpoint (Ollama default)
endpoint = "{DEFAULT_ENDPOINT}"

# Model name (must be available in your endpoint)
# For Ollama: run `ollama pull llama3.2` first
model = "{DEFAULT_MODEL}"

# Creativity: 0.0 = focused, 1.0 = creative
temperature = {DEFAULT_TEMPERATURE}

# Max tokens in the response
max_tokens = {DEFAULT_MAX_TOKENS}

# Where to save the CSV log (use absolute path or ~ for home)
log_path = "{DEFAULT_LOG_PATH}"
"""

    config_file.write_text(content)
    print(f"Created config file: {config_file}")
    print("Edit it to customize your settings, or run 'social-post-drafter config' to see current values.")
    return 0


def cmd_log(args) -> int:
    log_path = Path(args.log_file) if args.log_file else Config.load().log_path

    if not log_path.exists():
        print(f"Log file not found: {log_path}")
        print("Run 'social-post-drafter draft' to create some entries first.")
        return 1

    try:
        with log_path.open("r", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
    except Exception as exc:
        print(f"Error reading log file: {exc}", file=sys.stderr)
        return 1

    if not rows:
        print("Log is empty.")
        return 0

    # Filter by platform if requested
    if args.platform:
        platform_filter = args.platform.lower().strip()
        rows = [r for r in rows if r.get("platform", "").lower() == platform_filter]

    # Take last N entries
    rows = rows[-args.limit:]

    if not rows:
        print(f"No entries found" + (f" for platform '{args.platform}'" if args.platform else ""))
        return 0

    # Print header
    print(f"{'Timestamp':<27} {'Platform':<10} {'Chars':>6} {'Over':>4}  Topic / Preview")
    print("-" * 100)

    for row in rows:
        ts = row.get("timestamp", "")[:26]
        platform = row.get("platform", "")
        chars = row.get("char_count", "")
        over = row.get("over_limit", "")
        topic = row.get("topic", "")
        text = row.get("text", "")

        if args.full:
            preview = text
        else:
            preview = text[:80] + ("…" if len(text) > 80 else "")

        print(f"{ts:<27} {platform:<10} {chars:>6} {over:>4}  {topic}: {preview}")

    return 0


def cmd_draft(args) -> int:
    cfg = Config.load()
    client = OpenAICompatibleClient(
        args.endpoint or cfg.endpoint,
        args.model or cfg.model,
        cfg.temperature,
        cfg.max_tokens,
    )
    try:
        result = draft(args.topic, args.platform, args.tone, client)
    except DrafterError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    # Override limit check if --max-chars provided
    if args.max_chars is not None:
        result.limit = args.max_chars
        result.over_limit = result.char_count > args.max_chars

    print(result.text)
    if result.over_limit:
        limit_str = f"{result.limit}" if result.limit is not None else "unknown"
        print(
            f"⚠  Heads up: {result.char_count} chars exceeds {result.platform} limit of {limit_str}. "
            f"Consider editing or posting as a thread.",
            file=sys.stderr,
        )
    log_path = Path(args.log or cfg.log_path)
    append(log_path, result)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "platforms":
        return cmd_platforms(args)

    if args.command == "config":
        return cmd_config(args)

    if args.command == "log":
        return cmd_log(args)

    if args.command == "draft":
        return cmd_draft(args)

    parser.error("unknown command")
    return 2


if __name__ == "__main__":
    sys.exit(main())