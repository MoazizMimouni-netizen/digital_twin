import numpy as np, pandas as pd

rng = np.random.default_rng(42)
t = np.arange(365)
dates = pd.date_range("2025-01-01", periods=365, freq="D")

oil = 1500 * np.exp(-0.0015 * t) + rng.normal(0, 30, 365)
whp = 400 + 0.05 * t + rng.normal(0, 5, 365)
wc = np.clip(0.05 + 0.0008 * t + rng.normal(0, 0.01, 365), 0, 1)

df = pd.DataFrame({"date": dates, "oil_rate_stbd": oil.round(1),
                   "whp_psi": whp.round(1), "water_cut": wc.round(3)})

df.loc[100:104, "oil_rate_stbd"] = 0          # shut-in
df.loc[[50, 51, 200], "whp_psi"] = np.nan     # missing values
df.loc[250, "oil_rate_stbd"] = 9999           # sensor error
df["date"] = df["date"].dt.strftime("%d/%m/%Y")  # dates stored as text

df.to_csv("well_practice.csv", index=False)