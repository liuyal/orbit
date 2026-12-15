# ================================================================
# JFT API
# Description: FastAPI backend for the JFT application.
# Author: Jerry
# License: MIT
# ================================================================

# app/cache.py

from cachetools import TTLCache

from backend.app.app_def import (
    CACHE_MAX_SIZE,
    CACHE_TTL_SECONDS
)
from backend.app.utility import (
    p_cache_key,
    tc_cache_prefix
)

# ---------------------------------------------------------------------------
# Cache configuration
# ---------------------------------------------------------------------------
# maxsize  – maximum number of distinct cache entries before LRU eviction.
# ttl      – seconds before a cached entry automatically expires.
#
# Cache keys used across the application
# ---------------------------------------------------------------------------

CACHE: TTLCache = TTLCache(maxsize=CACHE_MAX_SIZE, ttl=CACHE_TTL_SECONDS)


def cache_get(key: str):
    """Return cached value for key, or None if missing / expired."""

    return CACHE.get(key)


def cache_set(key: str, value) -> None:
    """Store value in cache under key."""

    CACHE[key] = value


def cache_invalidate(*keys: str) -> None:
    """Remove one or more specific keys from the cache."""

    for key in keys:
        CACHE.pop(key, None)


def cache_invalidate_prefix(prefix: str) -> None:
    """Remove all cache entries whose key starts with prefix."""

    for key in list(CACHE.keys()):
        if key.startswith(prefix):
            # If prefix provided and key matches, invalidate it
            CACHE.pop(key, None)


def cache_invalidate_project(project_key: str) -> None:
    """Remove every cached entry belonging to a project."""

    cache_invalidate(p_cache_key(project_key))
    cache_invalidate_prefix(tc_cache_prefix(project_key))


def cache_clear_all() -> None:
    """Remove all entries from the cache."""

    CACHE.clear()
