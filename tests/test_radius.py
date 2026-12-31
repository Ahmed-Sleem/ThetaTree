"""Q: Does the radius rule use only earlier messages (causality)?"""
import math
import random
import pytest
from thetatree.radius import causal_radius, NEUTRAL_RADIUS


def test_later_messages_do_not_change_earlier_radii():
    # Q: if I append messages after message i, does radius i change?
    rng = random.Random(1)
    sessions = [1] * 6 + [2] * 6 + [3] * 6
    raws = [rng.gauss(0, 1) for _ in sessions]
    base = causal_radius(sessions[:12], raws[:12], m0=3)
    full = causal_radius(sessions, raws, m0=3)
    assert full[:12] == base


def test_cold_start_is_neutral_until_m0_history():
    # Q: are the first messages (too little history) given 0.5, not skipped?
    r = causal_radius([1] * 5, [0.1, 0.9, -0.4, 0.3, 2.0], m0=10)
    assert r == [NEUTRAL_RADIUS] * 5


def test_session_one_uses_earlier_messages_of_session_one():
    # Q: does session 1 use its own earlier messages once M0 is reached?
    raws = [float(i) for i in range(6)]  # 0..5, increasing
    r = causal_radius([1] * 6, raws, m0=3)
    assert r[:3] == [NEUTRAL_RADIUS] * 3
    # message 3 is scored against exactly the history 0,1,2 (not against itself or later)
    from statistics import mean, pstdev
    import math
    hist = [0.0, 1.0, 2.0]
    expect = 1 / (1 + math.exp(-(3.0 - mean(hist)) / pstdev(hist)))
    assert r[3] == pytest.approx(expect)


def test_later_session_uses_all_earlier_sessions_only():
    # Q: does a session-2 message see session 1 but not its own session?
    sessions = [1, 1, 1, 2, 2]
    raws = [0.0, 0.0, 0.0, 100.0, -100.0]
    r = causal_radius(sessions, raws, m0=3)
    # history for session 2 = the three session-1 messages (all 0.0): sd floored
    assert r[3] > 0.99 and r[4] < 0.01


def test_radius_in_unit_interval_and_monotone_in_raw():
    # Q: is the radius always in (0, 1) and increasing in the raw score?
    base = [0.0, 1.0, -1.0, 0.5, -0.5, 2.0, -2.0, 0.2, 0.8, 1.2]
    sessions = [1] * 11  # ten history messages plus the probe message
    grid = [-3, -1, 0, 1, 3]
    radii = []
    for g in grid:
        r = causal_radius(sessions, base + [g], m0=5)[-1]
        assert 0.0 < r < 1.0 and not math.isnan(r)
        radii.append(r)
    assert radii == sorted(radii)


def test_rejects_out_of_order_sessions():
    # Q: does the rule refuse a conversation not in chronological order?
    try:
        causal_radius([2, 1], [0.0, 0.0])
    except ValueError:
        return
    raise AssertionError("expected ValueError")
