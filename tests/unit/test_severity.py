"""Severity engine unit tests."""

from __future__ import annotations

import pytest
from backend.core.severity import SeverityBand, severity_band, severity_score


def test_score_multiplies_factors() -> None:
    assert severity_score(9, 8, 7) == 504


def test_score_minimum() -> None:
    assert severity_score(1, 1, 1) == 1


@pytest.mark.parametrize(
    ("score", "band"),
    [
        (504, SeverityBand.CRITICAL),
        (400, SeverityBand.CRITICAL),
        (250, SeverityBand.HIGH),
        (200, SeverityBand.HIGH),
        (100, SeverityBand.MEDIUM),
        (80, SeverityBand.MEDIUM),
        (79, SeverityBand.LOW),
        (1, SeverityBand.LOW),
    ],
)
def test_severity_bands(score: int, band: SeverityBand) -> None:
    assert severity_band(score) == band


@pytest.mark.parametrize("factor", [0, 11, -1])
def test_invalid_factor_raises(factor: int) -> None:
    with pytest.raises(ValueError):
        severity_score(factor, 5, 5)
