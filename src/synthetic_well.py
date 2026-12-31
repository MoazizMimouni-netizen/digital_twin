import numpy as np, pandas as pd

def generate_well(n_days=365, seed=42, start="2025-01-01", depth_ft=7000):
    """Placeholder physics: linear IPR + linear VLP (replaced by the nodal solver in Week 5)."""
    rng = np.random.default_rng(seed)
    t = np.arange(n_days)
    idx = pd.date_range(start, periods=n_days, freq="D", name="date")

    # Hidden truth
    pr = 3500 - 0.2 * t
    j = 2.0 * np.exp(-0.0002 * t)
    mult = np.ones(n_days)

    # Operating conditions
    wc = np.clip(0.05 + 0.0006 * t, 0, 0.95)
    gor = 600 + 0.2 * t
    n_steps = int(np.ceil(n_days / 60))
    whp_base = 350 + np.repeat(rng.normal(0, 15, n_steps), 60)[:n_days]
    whp = whp_base + rng.normal(0, 3, n_days)

    # Physics
    grad = 0.35 * (1 - wc) + 0.433 * wc            # psi/ft
    g = depth_ft * grad
    a = 0.2 * mult
    liq = np.clip(j * (pr - whp - g) / (1 + j * a), 0, None)
    pwf = whp + g + a * liq
    oil_true = liq * (1 - wc)

    # What the sensors report (noise on top of the truth)
    obs = pd.DataFrame({
        "oil_rate_stbd": oil_true * (1 + rng.normal(0, 0.02, n_days)),
        "whp_psi": whp,
        "bhp_psi": pwf + rng.normal(0, 5, n_days),
        "water_cut": np.clip(wc + rng.normal(0, 0.005, n_days), 0, 1),
        "gor_scf_stb": gor + rng.normal(0, 10, n_days),
        "choke_64ths": np.round(36 - 0.2 * (whp_base - 350)),
    }, index=idx)
    obs["gas_mscfd"] = obs["oil_rate_stbd"] * obs["gor_scf_stb"] / 1000

    truth = pd.DataFrame({"pr_true": pr, "j_true": j, "vlp_mult_true": mult,
                          "pwf_true": pwf, "oil_rate_true": oil_true}, index=idx)
    return obs, truth


def add_field_mess(obs, seed=7):
    """Make clean sensor data look like real field data."""
    rng = np.random.default_rng(seed)
    df, n = obs.copy(), len(obs)
    for start, length in [(60, 3), (150, 6), (280, 2)]:          # shut-ins
        idx = df.index[start:start + length]
        df.loc[idx, ["oil_rate_stbd", "gas_mscfd"]] = 0
        df.loc[idx, "whp_psi"] += 150
        df.loc[idx, "bhp_psi"] += 200
    for col in ["whp_psi", "water_cut"]:                          # random gaps
        miss = rng.choice(n, size=7, replace=False)
        df.iloc[miss, df.columns.get_loc(col)] = np.nan
    df.iloc[200:210, df.columns.get_loc("bhp_psi")] = np.nan      # gauge outage
    spikes = rng.choice(n, size=3, replace=False)                 # sensor spikes
    df.iloc[spikes, df.columns.get_loc("oil_rate_stbd")] *= 2.5
    df.iloc[120, df.columns.get_loc("whp_psi")] = -999            # placeholder value
    return df