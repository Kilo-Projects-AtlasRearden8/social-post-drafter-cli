"""Command-line interface for the social post drafter."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .client import DrafterError, OpenAICompatibleClient
from .config import Config
from .drafter import draft, known_platforms
from .log import append
from .platforms import limit_for


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="social-post-drafter",
        description=(
            "Draft social-media posts with a local-first, OpenAI-compatible "
            "LLM endpoint (default Ollama)."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version="social-post-drafter 0.1.0",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_draft = sub.add_parser("draft", help="Draft a post for a platform")
    p_draft.add_argument("--topic", required=True, help="Post topic")
    p_draft.add_argument("--platform", required=True, help="Target platform")
    p_draft.add_argument("--tone", default="friendly", help="Post tone")
    p_draft.add_argument("--endpoint", help="LLM endpoint (overrides config)")
    p_draft.add_argument("--model", help="Model name (overrides config)")
    p_draft.add_argument("--log", help="CSV log path (overrides config)")

    sub.add_parser("platforms", help="List supported platforms and limits")
    sub.add_parser("config", help="Show resolved configuration")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "platforms":
        for name in known_platforms():
            print(f"{name:12} {limit_for(name)}")
        return 0

    if args.command == "config":
        cfg = Config.load()
        print(f"endpoint: {cfg.endpoint}")
        print(f"model: {cfg.model}")
        print(f"temperature: {cfg.temperature}")
        print(f"max_tokens: {cfg.max_tokens}")
        print(f"log: {cfg.log_path}")
        return 0

    if args.command == "draft":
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
        print(result.text)
        if result.over_limit:
            print(
                f"warning: {result.char_count} chars exceeds {result.platform} "
                f"limit of {result.limit}",
                file=sys.stderr,
            )
        log_path = Path(args.log or cfg.log_path)
        append(log_path, result)
        return 0

    parser.error("unknown command")
    return 2


if __name__ == "__main__":
    sys.exit(main())
