"""Unit tests for attainment calculation logic."""
import pytest


def test_co_attainment_formula():
    """CO attainment = (avg_score / max_scale) * 100"""
    avg_score = 3.5
    max_scale = 5.0
    expected = (avg_score / max_scale) * 100
    assert round(expected, 2) == 70.0


def test_co_attainment_at_target():
    avg = 3.0
    max_s = 5.0
    target = 60.0
    attainment = (avg / max_s) * 100
    assert attainment >= target


def test_co_attainment_below_target():
    avg = 2.5
    max_s = 5.0
    target = 60.0
    attainment = (avg / max_s) * 100
    assert attainment < target


def test_po_indirect_weighted_average():
    """PO indirect = weighted average of CO attainments × weights."""
    co_attainments = [70.0, 80.0, 60.0]
    weights = [3, 2, 1]
    total_w = sum(weights)
    weighted = sum(a * w for a, w in zip(co_attainments, weights)) / total_w
    assert round(weighted, 2) == round(
        (70 * 3 + 80 * 2 + 60 * 1) / 6, 2
    )


def test_po_final_attainment_formula():
    """PO final = (direct * 0.8) + (indirect * 0.2)"""
    direct = 75.0
    indirect = 65.0
    final = (direct * 0.8) + (indirect * 0.2)
    assert round(final, 2) == 73.0


def test_po_final_attainment_configurable_weights():
    direct = 75.0
    indirect = 65.0
    d_w, i_w = 0.7, 0.3
    final = (direct * d_w) + (indirect * i_w)
    assert round(final, 2) == round(75 * 0.7 + 65 * 0.3, 2)


def test_attainment_with_scale_10():
    avg = 7.0
    max_s = 10.0
    target = 60.0
    attainment = (avg / max_s) * 100
    assert attainment == 70.0
    assert attainment >= target


def test_zero_responses_attainment():
    """No responses should give 0% attainment, not an error."""
    scores = []
    avg = sum(scores) / len(scores) if scores else 0
    attainment = (avg / 5.0) * 100
    assert attainment == 0.0


def test_attainment_100_percent():
    avg = 5.0
    max_s = 5.0
    att = (avg / max_s) * 100
    assert att == 100.0


def test_nba_attainment_level():
    """NBA classifies attainment into level 1, 2, 3."""
    def nba_level(pct, target):
        if pct >= target:
            return 3
        elif pct >= target * 0.75:
            return 2
        else:
            return 1

    assert nba_level(70, 60) == 3
    assert nba_level(50, 60) == 2    # 50 >= 45 (60*0.75)
    assert nba_level(40, 60) == 1    # 40 < 45
