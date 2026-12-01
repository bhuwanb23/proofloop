"""Radius (blast radius) scoring.

Radius measures how many entities are affected.
"""

from __future__ import annotations


def radius_score(affected_count: int) -> int:
    count = max(1, int(affected_count or 1))
    if count <= 1:
        return 1
    if count <= 10:
        return 3
    if count <= 100:
        return 5
    if count <= 1000:
        return 8
    return 10
