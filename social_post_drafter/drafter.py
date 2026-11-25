"""Drafting logic: prompts, platform limits, and over-limit warnings."""

from __future__ import annotations

from dataclasses import dataclass

from .client import ChatMessage, DrafterError, OpenAICompatibleClient
from .platforms import limit_for, normalize, platform_names

SYSTEM_PROMPT = (
    "You are a helpful social-media writing assistant for authors and small businesses. "
    "Write a single, plain-English post in a warm, friendly, beginner-friendly tone. "
    "Do not include hashtags unless asked. Do not wrap the post in quotation marks. "
    "Return only the post text, nothing else."
)


@dataclass
class Draft:
    platform: str
    topic: str
    tone: str
    text: str
    char_count: int
    limit: int | None
    over_limit: bool


def build_prompt(topic: str, platform: str, tone: str) -> list[ChatMessage]:
    user = (
        f"Write a {tone} social-media post for {platform} about: {topic}\n"
        "Keep it short, engaging, and appropriate for the platform."
    )
    return [
        ChatMessage("system", SYSTEM_PROMPT),
        ChatMessage("user", user),
    ]


def draft(
    topic: str,
    platform: str,
    tone: str,
    client: OpenAICompatibleClient,
) -> Draft:
    """Draft a single post using the given LLM client."""
    platform_key = normalize(platform)
    limit = limit_for(platform_key)
    messages = build_prompt(topic, platform_key, tone)
    text = client.chat(messages)
    char_count = len(text)
    over_limit = limit is not None and char_count > limit
    return Draft(
        platform=platform_key,
        topic=topic,
        tone=tone,
        text=text,
        char_count=char_count,
        limit=limit,
        over_limit=over_limit,
    )


def known_platforms() -> list[str]:
    """Return supported platform keys, sorted alphabetically."""
    return platform_names()
