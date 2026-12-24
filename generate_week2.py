import numpy as np, pandas as pd

rng = np.random.default_rng(0)
n = 730
t = np.arange(n)
dates = pd.date_range("2024-01-01", periods=n, freq="D")

oil = 1500 * np.exp(-0.001 * t) + 60 * np.sin(2 * np.pi * t / 90) + rng.normal(0, 25, n)
whp = 400 + 0.03 * t + rng.normal(0, 5, n)
wc = np.clip(0.05 + 0.0006 * t + rng.normal(0, 0.01, n), 0, 1)

df = pd.DataFrame({"oil_rate": oil, "whp": whp, "water_cut": wc}, index=dates)
df.to_csv("well_week2.csv")