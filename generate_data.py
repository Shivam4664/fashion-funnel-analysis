"""SYNTHETIC fashion e-commerce sessions with planted funnel problems."""
import numpy as np, pandas as pd

rng = np.random.default_rng(7)
n = 100_000
d = pd.DataFrame({
    "session_id": np.arange(1, n + 1),
    "date": rng.choice(pd.date_range("2026-07-01", "2026-12-27"), n),
    "device": rng.choice(["Android", "iOS", "Web"], n, p=[.6, .2, .2]),
    "category": rng.choice(["Men", "Women", "Kids", "Footwear"], n, p=[.3, .4, .1, .2]),
    "city_tier": rng.choice(["Tier 1", "Tier 2", "Tier 3"], n, p=[.45, .3, .25]),
    "user_type": rng.choice(["New", "Returning"], n, p=[.4, .6]),
})
d["cart_value"] = rng.gamma(6, 300, n).round()

p_view = np.full(n, .72)
p_cart = np.where(d.category == "Footwear", .24, .38)       # planted: footwear size doubts
p_checkout = np.where(d.user_type == "New", .52, .66)       # planted: new-user sign-up friction
p_buy = np.where((d.device == "Android") & (d.city_tier == "Tier 3"), .40, .66)  # planted: payment issue

d["visited"] = 1
alive = np.ones(n, bool)
for col, p in [("viewed", p_view), ("carted", p_cart), ("checkout", p_checkout), ("purchased", p_buy)]:
    alive = alive & (rng.random(n) < p)
    d[col] = alive.astype(int)
d.to_csv("sessions.csv", index=False)
print("sessions.csv written")
