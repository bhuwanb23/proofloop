"""Frequency scoring.

Frequency measures how often the failure happens.
"""

from __future__ import annotations


def frequency_score(occurrence_count: int) -> int:
    count = max(1, int(occurrence_count or 1))
    if count <= 1:
        return 1
    if count <= 10:
        return 3
    if count <= 100:
        return 5
    if count <= 500:
        return 8
    return 10
