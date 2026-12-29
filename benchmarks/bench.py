"""Print the exact toy-model tables behind the README findings."""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vlaprefetch_lab import (
    LATENCY_FAST,
    LATENCY_SLOW,
    deadline_flip_census,
    lookahead_to_hide,
    makespan,
    max_lookahead_above,
    mcnemar_chi2_bounds,
    on_time_gain,
    rounding_inversion,
    transfer_penalties,
    transfer_sign_test,
    wilson_interval,
)


def show(title, rows):
    print(f"\n== {title} ==")
    for row in rows:
        print("  " + row)


gain = on_time_gain()
show("On-time success 2.9% -> 9.7% (17.6 s planner)", [
    f"gain            {gain['points']} points = {float(gain['points']):.1f} pp",
    f"ratio           {gain['ratio']} = {float(gain['ratio']):.4f}x",
    f"odds ratio      {gain['odds_ratio']} = {float(gain['odds_ratio']):.4f}",
    f"headroom closed {gain['headroom_closed']} = "
    f"{float(gain['headroom_closed']) * 100:.2f}%",
    f"still late      {gain['still_late']} = 90.3%",
    f"episodes/extra  {gain['episodes_per_extra_on_time']} = "
    f"{float(gain['episodes_per_extra_on_time']):.2f}",
])

compatible = rounding_inversion(500)
show("Rounding inversion of 2.9% / 9.7% (1 dp)", [
    f"smallest compatible n: {compatible[0][0]} "
    f"(counts {compatible[0][1]} -> {compatible[0][2]})",
    f"compatible n <= 500: {len(compatible)} of 500",
    "first few: " + ", ".join(str(c[0]) for c in compatible[:8]),
])

rows = []
for latency, name in [(LATENCY_FAST, "1.4 s"), (LATENCY_SLOW, "17.6 s")]:
    for e in [1, 2, 5, 10, 20]:
        wait = makespan(5, latency, Fraction(e), False)
        pipe = makespan(5, latency, Fraction(e), True)
        rows.append(f"L={name} e={e:>2}s wait={float(wait):6.1f}s "
                    f"pipeline={float(pipe):6.1f}s "
                    f"speedup={float(wait / pipe):.3f}x")
show("Makespan, 5 subgoals: wait-for-plan vs prefetch pipeline", rows)

rows = []
for latency, name in [(LATENCY_SLOW, "17.6 s"), (LATENCY_FAST, "1.4 s")]:
    c = deadline_flip_census(latency)
    rows.append(f"L={name}: flips {c['flips']}/{c['total']} "
                f"({c['flips'] / c['total'] * 100:.1f}%), "
                f"both on-time {c['both']}, neither {c['neither']}")
show("Deadline-flip census (exec 0.5-20 s x deadline 10-200 s)", rows)

rows = []
for e in [1, 2, 5, 10, 20]:
    rows.append(f"e={e:>2}s lookahead to hide 17.6 s: "
                f"{lookahead_to_hide(LATENCY_SLOW, Fraction(e))}, "
                f"to hide 1.4 s: {lookahead_to_hide(LATENCY_FAST, Fraction(e))}")
for a in [Fraction(4, 5), Fraction(9, 10), Fraction(19, 20), Fraction(99, 100)]:
    rows.append(f"per-step validity a={a}: max lookahead with a^k >= 1/2 "
                f"is k={max_lookahead_above(a)}")
show("Lookahead needed vs lookahead accuracy decay", rows)

pen = transfer_penalties()
lo, hi = wilson_interval(15, 18)
show("Frozen-rule transfers: behind in 15 of 18", [
    f"share behind {pen['behind_share']} = 83.3%, "
    f"Wilson95 [{lo * 100:.1f}%, {hi * 100:.1f}%]",
    f"sign-test tail P(X>=15 | Bin(18, 1/2)) = {transfer_sign_test()} "
    f"= {float(transfer_sign_test()) * 100:.3f}%",
    f"penalty latency/deadline = {pen['latency_over_deadline']} "
    f"= {float(pen['latency_over_deadline']):.3f}x, "
    f"difference {pen['latency_minus_deadline']} points",
    f"penalty vs synthetic selector edge: latency "
    f"{pen['latency_over_selector_edge']}x, deadline "
    f"{pen['deadline_over_selector_edge']}x",
])

rows = []
for n in [100, 103, 500, 1000]:
    lo_c, hi_c = mcnemar_chi2_bounds(n)
    rows.append(f"n={n:>4}: McNemar chi2 in [{float(lo_c):.2f}, {float(hi_c):.2f}]"
                f"  (5% critical value 3.841)")
show("McNemar bounds from the 2.9%/9.7% marginals alone", rows)
