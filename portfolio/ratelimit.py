"""
Fixed-window rate limits kept in the shared database cache.

Each window gets its own cache key (the window number is part of the key), so a
count always expires at the end of its window. This avoids cache.incr(), which on
the database cache resets the expiry to the 5-minute default.

    if ratelimit.is_limited('contact:1.2.3.4', limit=5, window=3600): ...
    ratelimit.count('contact:1.2.3.4', window=3600)

Counts are approximate under heavy concurrency (read, then write). That is fine
for a portfolio: the goal is to stop abuse, not to bill to the exact message.
"""

import time

from django.core.cache import cache


def _window_number(window):
    return int(time.time() // window)


def _key(name, window):
    return f'ratelimit:{name}:{_window_number(window)}'


def used(name, window):
    return cache.get(_key(name, window), 0)


def is_limited(name, limit, window):
    """True once `limit` actions were counted in the current window (a limit of 0 blocks everything)."""
    return used(name, window) >= limit


def count(name, window):
    key = _key(name, window)
    cache.set(key, cache.get(key, 0) + 1, window)
