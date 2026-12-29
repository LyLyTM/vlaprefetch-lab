"""Exact toy models around latency-aware VLA plan prefetching headlines.

Source numbers come only from the abstract of arXiv:2612.41960
("Don't Wait for the Brain: Latency-Aware Plan Prefetching and
Re-grounding for Hierarchical VLA Agents", Liu et al., submitted
25 Dec 2026): a 17.6 s reasoning planner whose on-time success rises
from 2.9% to 9.7% with the scheduler, a 1.4 s local planner with no
statistically significant improvement, a frozen per-condition rule
selector that falls behind in 15 of 18 transfers after latency or
deadline changes (by up to 38 points after a latency change, 12 after
a deadline change), and a selector that is up to 6 points better with
a synthetic planner while merely matching with real planners.

Everything here is a self-built formalisation with exact Fraction
arithmetic: on-time gain ratios, rounding inversion of the reported
percentages, wait-vs-pipeline makespans, a deadline-flip census,
lookahead-accuracy decay, transfer sign tests and McNemar bounds
from marginals. No planner, VLA policy, benchmark or simulation from
the paper is reproduced.
"""

from fractions import Fraction
from math import comb, sqrt

# Headline numbers from the abstract.
LATENCY_SLOW = Fraction(176, 10)   # 17.6 s reasoning planner
LATENCY_FAST = Fraction(14, 10)    # 1.4 s local planner
ON_TIME_BEFORE = Fraction(29, 1000)   # 2.9%
ON_TIME_AFTER = Fraction(97, 1000)    # 9.7%
TRANSFERS_BEHIND = 15
TRANSFERS_TOTAL = 18
PENALTY_LATENCY = 38    # points, after a latency change
PENALTY_DEADLINE = 12   # points, after a deadline change
SELECTOR_EDGE_SYNTHETIC = 6  # points, synthetic planner only


def on_time_gain():
    """Exact gain arithmetic for 2.9% -> 9.7% on-time success."""
    before, after = ON_TIME_BEFORE, ON_TIME_AFTER
    return {
        "points": (after - before) * 100,
        "ratio": after / before,
        "odds_ratio": (after / (1 - after)) / (before / (1 - before)),
        "headroom_closed": (after - before) / (1 - before),
        "still_late": 1 - after,
        "episodes_per_extra_on_time": 1 / (after - before),
    }


def _rounds_to(k, n, tenths_of_percent):
    """True if 100*k/n percent rounds (half up, 1 dp) to the target."""
    return (2000 * k + n) // (2 * n) == tenths_of_percent


def rounding_inversion(limit=500):
    """Episode counts n compatible with both 2.9% and 9.7% (1 dp).

    The abstract does not state the episode count; this census shows
    which denominators could have produced both rounded percentages.
    """
    compatible = []
    for n in range(1, limit + 1):
        before = [k for k in range(n + 1) if _rounds_to(k, n, 29)]
        after = [k for k in range(n + 1) if _rounds_to(k, n, 97)]
        if before and after:
            compatible.append((n, before, after))
    return compatible


def makespan(n_subgoals, latency, exec_time, prefetch):
    """Toy makespan for n subgoals, planner latency L, exec time e.

    Wait-for-plan: every subgoal pays L + e serially.
    Prefetch pipeline: the planner works sequentially from t=0, plan i
    is ready at (i+1)*L, execution of subgoal i starts at
    max(previous exec end, plan ready). Exact Fraction arithmetic.
    """
    if not prefetch:
        return n_subgoals * (latency + exec_time)
    t = Fraction(0)
    for i in range(n_subgoals):
        t = max(t, (i + 1) * latency) + exec_time
    return t


def deadline_flip_census(latency, n_subgoals=5):
    """Grid census: exec 0.5..20 s step 0.5, deadline 10..200 step 5.

    Counts cells where prefetching flips the episode from late to
    on-time, where both policies are on-time, and where neither is.
    """
    flips = both = neither = total = 0
    for ei in range(1, 41):
        e = Fraction(ei, 2)
        wait = makespan(n_subgoals, latency, e, False)
        pipe = makespan(n_subgoals, latency, e, True)
        for deadline in range(10, 201, 5):
            total += 1
            w_ok, p_ok = wait <= deadline, pipe <= deadline
            if p_ok and not w_ok:
                flips += 1
            elif w_ok and p_ok:
                both += 1
            elif not w_ok and not p_ok:
                neither += 1
    return {"flips": flips, "both": both, "neither": neither, "total": total}


def lookahead_to_hide(latency, exec_time):
    """Smallest lookahead k with k*exec_time >= latency (exact ceil)."""
    ratio = latency / exec_time
    k = ratio.numerator // ratio.denominator
    return k if ratio == k else k + 1


def lookahead_accuracy(accuracy, k):
    """Toy: a plan k subgoals ahead is still valid with prob. a**k."""
    return accuracy ** k


def max_lookahead_above(accuracy, threshold=Fraction(1, 2), cap=200):
    """Largest k with a**k >= threshold (0 if even k=1 fails)."""
    best = 0
    for k in range(1, cap + 1):
        if accuracy ** k >= threshold:
            best = k
        else:
            break
    return best


def transfer_sign_test(behind=TRANSFERS_BEHIND, total=TRANSFERS_TOTAL):
    """Exact one-sided sign-test tail P(X >= behind), X~Bin(total, 1/2)."""
    tail = sum(comb(total, k) for k in range(behind, total + 1))
    return Fraction(tail, 2 ** total)


def wilson_interval(k, n, z=1.959964):
    """Wilson score interval (float; the only non-exact helper)."""
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half


def mcnemar_chi2_bounds(n, before=ON_TIME_BEFORE, after=ON_TIME_AFTER):
    """McNemar chi2 range compatible with the two marginals alone.

    With discordant shares b (late->on-time) and c (on-time->late),
    b - c = after - before and b + c ranges over
    [after - before, after + before]; chi2 = n (b-c)^2 / (b+c).
    """
    diff = after - before
    lo = n * diff * diff / (after + before)
    hi = n * diff * diff / diff
    return lo, hi


def transfer_penalties():
    """Exact comparisons among the 38 / 12 / 6 point headline gaps."""
    return {
        "latency_over_deadline": Fraction(PENALTY_LATENCY, PENALTY_DEADLINE),
        "latency_minus_deadline": PENALTY_LATENCY - PENALTY_DEADLINE,
        "latency_over_selector_edge": Fraction(
            PENALTY_LATENCY, SELECTOR_EDGE_SYNTHETIC),
        "deadline_over_selector_edge": Fraction(
            PENALTY_DEADLINE, SELECTOR_EDGE_SYNTHETIC),
        "behind_share": Fraction(TRANSFERS_BEHIND, TRANSFERS_TOTAL),
    }
