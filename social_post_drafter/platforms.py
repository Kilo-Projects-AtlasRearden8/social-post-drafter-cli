"""Platform character limits for social-media drafts."""

from __future__ import annotations

PLATFORMS: dict[str, int] = {
    "x": 280,
    "twitter": 280,
    "bluesky": 300,
    "threads": 500,
    "mastodon": 500,
    "linkedin": 3000,
    "facebook": 2000,
    "instagram": 2200,
    "tiktok": 2200,
    "reddit": 40000,
}


def platform_names() -> list[str]:
    """Return supported platform keys, sorted alphabetically."""
    return sorted(PLATFORMS)


def limit_for(platform: str) -> int | None:
    """Return the character limit for a platform, or None if unknown."""
    return PLATFORMS.get(platform.lower().strip())


def normalize(platform: str) -> str:
    """Normalize a platform name to its canonical lowercase key."""
    return platform.lower().strip()
