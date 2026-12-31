"""Funnel by stage, worst segments against everyone else, and rupees at stake."""
import numpy as np, pandas as pd
from scipy.stats import norm

d = pd.read_csv("sessions.csv")
stages = ["visited", "viewed", "carted", "checkout", "purchased"]
funnel = pd.DataFrame({"stage": stages, "sessions": [d[s].sum() for s in stages]})
funnel["from_previous_pct"] = (funnel.sessions / funnel.sessions.shift() * 100).round(1)
funnel["lost"] = funnel.sessions.shift() - funnel.sessions
funnel.to_csv("funnel_summary.csv", index=False)
print(funnel.to_string(index=False))

aov = d[d.purchased == 1].cart_value.mean()
segments = [["device"], ["category"], ["city_tier"], ["user_type"], ["device", "city_tier"]]
tests = sum(d.groupby(c).ngroups for c in segments) * 4
rows = []
for prev, nxt in zip(stages, stages[1:]):
    base = d[d[prev] == 1]
    overall_to_buy = base[base[nxt] == 1].purchased.mean()   # share of next stage that buys
    for cols in segments:
        for key, seg in base.groupby(cols):
            rest = base.drop(seg.index)
            a, b = seg[nxt].mean(), rest[nxt].mean()
            pooled = base[nxt].mean()
            z = (a - b) / np.sqrt(pooled * (1 - pooled) * (1 / len(seg) + 1 / len(rest)))
            # Bonferroni correction, because many segments are tested
            if a < b and 2 * norm.sf(abs(z)) * tests < .05:
                extra = (b - a) * len(seg) * overall_to_buy
                rows.append([f"{prev} to {nxt}", " + ".join(key), round(a * 100, 1), round(b * 100, 1),
                             len(seg), round(extra), round(extra * aov)])
r = pd.DataFrame(rows, columns=["step", "segment", "segment_pct", "rest_pct", "sessions",
                                "extra_orders_if_fixed", "est_value_rs"])
r = r.sort_values("est_value_rs", ascending=False)
r.to_csv("opportunities.csv", index=False)
print(r.to_string(index=False))
