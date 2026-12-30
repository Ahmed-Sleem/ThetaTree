"""Causal, conversation-relative radius (CONTRACT_V3 §2; decisions D44, D45).

Rule, for a message m written in session k with raw score s:
  * if k >= 2: history = raw scores of all messages in sessions < k;
  * if k == 1: history = raw scores of earlier messages in session 1;
  * if len(history) < M0: radius = 0.5 (neutral cold start, no message skipped);
  * else: z = (s - mean(history)) / max(std(history), 1e-3); radius = sigmoid(z).
Only earlier messages are used, so a radius never depends on the future.
"""
import math

DEFAULT_M0 = 10
NEUTRAL_RADIUS = 0.5
SD_FLOOR = 1e-3


def _mean_std(values):
    n = len(values)
    mu = sum(values) / n
    var = sum((v - mu) ** 2 for v in values) / n
    return mu, math.sqrt(var)


def _sigmoid(z):
    z = max(-50.0, min(50.0, z))
    return 1.0 / (1.0 + math.exp(-z))


def _history(i, sessions, raws):
    """Raw scores allowed for message i under the session-end rule."""
    if sessions[i] == 1:
        return [raws[j] for j in range(i) if sessions[j] == 1]
    return [raws[j] for j in range(len(raws)) if sessions[j] < sessions[i]]


def radius_from_history(raw, history, m0=DEFAULT_M0):
    """Radius of one message given its raw score and the allowed history."""
    if len(history) < m0:
        return NEUTRAL_RADIUS
    mu, sd = _mean_std(history)
    return _sigmoid((raw - mu) / max(sd, SD_FLOOR))


def causal_radius(sessions, raws, m0=DEFAULT_M0):
    """Radii for one conversation, in chronological order.

    sessions: list of int session numbers (1-based), non-decreasing.
    raws: list of raw scores, same length.
    Each radius uses only messages before it, so the result for message i
    does not change when messages after i are appended.
    """
    if len(sessions) != len(raws):
        raise ValueError("sessions and raws must have the same length")
    if any(b < a for a, b in zip(sessions, sessions[1:])):
        raise ValueError("sessions must be non-decreasing (chronological order)")
    return [radius_from_history(raws[i], _history(i, sessions, raws), m0)
            for i in range(len(raws))]
