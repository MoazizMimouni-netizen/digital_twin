# Project log: Digital twin for oil well forecasting

## The idea

Build a small digital twin of a producing oil well. It forecasts daily oil rate with a hybrid approach (a physics-based decline curve, plus machine learning on the residual) and detects anomalies.

Targets from the plan:
- About 8% forecast error (MAPE)
- Anomaly detection reported with both recall and precision
- Week 3 moves from synthetic data to real Volve field data

Repo: https://github.com/MoazizMimouni-netizen/digital_twin

---

## Week 1: Setup, Python, pandas (done)

| Day | What was done | Key result |
|---|---|---|
| 1 | Conda environment `digital_twin`, Jupyter kernel, git, GitHub account | Fixed the Anaconda terms-of-service error and a failed scipy download |
| 2 | Python basics: functions, lists, dictionaries | `bpd_to_m3d`, average ignoring zeros, well dictionary |
| 3 | Generated a messy dataset and inspected it | Found 3 missing WHP values, a 9999 sensor error, 5 shut-in days, dates stored as text |
| 4 | Cleaned the data and wrote a decision log | Sensor error removed, shut-in flagged but kept, short gaps interpolated |
| 5 | `rolling`, `resample`, `diff`, `shift` | One NaN spreads through a 30-day rolling feature |
| 6 | Plots and the `01_week1_cleaning.ipynb` mini-project | Notebook reruns from the raw file to final charts |
| 7 | Pushed to GitHub, learning log, spoken checkpoint | Repo live. Fixed a wrong username in the remote URL |

**Main lesson:** each data problem gets its own treatment, and each one is recorded with what was found, what was done, and why.

### Week 1 decision log

| Issue | What I found | What I did | Why |
|---|---|---|---|
| Dates as text | `object` type, day/month/year format | `pd.to_datetime(dayfirst=True)`, set as index | Needed for sorting, plotting, time-based operations |
| Sensor error | One oil rate of 9999 STB/d | Replaced with `NaN`, left empty | Physically impossible, a bad measurement, not data |
| Shut-in | 5 consecutive days at 0 | Kept zeros, added `shut_in` flag | Real event. Flag lets me exclude it from decline fits |
| Missing WHP | 3 values in two short gaps | `interpolate(limit=3)` | Pressure barely changes in 1 to 2 days. A 30-day gap would not be interpolated |

---

## Week 2: Machine learning foundations (Days 1 to 5 done)

| Day | Topic | Results | Main lesson |
|---|---|---|---|
| 1 | Core ideas: X vs y, overfitting, supervised vs unsupervised | Depth experiment: depth 2 test MAE 183.4, depth 5 87.5, unlimited 60.3 (train MAE 0.0) | A train/test gap signals memorizing, but models are chosen by test error |
| 2 | Metrics by hand: MAE, RMSE, MAPE, sMAPE | Tiny example: 16.67, 19.15, 8.33%, 8.06% | MAPE breaks on zeros. RMSE punishes large errors |
| 3 | Data leakage | Random split 2.58%, chronological 8.78%, leaky feature 5.51% | Random splits flatter time series. Trees cannot extrapolate below their training range |
| 4 | Walk-forward validation | Gradient Boosting 4.56% (std 1.12), Random Forest 4.92% (std 1.81), Gradient Boosting without lag1 4.99% (std 1.32) | Walk-forward gives a more realistic error than one split. Fold 0 was worst (6.46%) |
| 5 | Isolation Forest | See table below | Raising contamination trades precision for recall |

### Day 5 results (15 injected anomalies, 40% rate drops)

| Contamination | Flagged | Recall | Precision |
|---|---|---|---|
| 0.01 | 8 | 0.53 | 1.00 |
| 0.03 | 22 | 1.00 | 0.68 |
| 0.05 | 37 | 1.00 | 0.41 |

Confusion matrix at 0.03: TN = 701, FP = 7, FN = 0, TP = 15.

**Main lesson:** the honest evaluation method (chronological, walk-forward) matters more than the model choice. Differences between models were small compared with the noise across folds.

**Caveat on Day 5:** the anomalies were large and the `roll7` baseline was computed before injection, so perfect recall is optimistic. Real anomalies are subtler and contaminate the baseline.

---

## Housekeeping to close out

- [ ] Day 4: actual-vs-predicted plot for the last fold, and the paper diagram (train sizes 573, 603, 633, 663, 693 days)
- [ ] Day 5: commit and push
- [ ] Remove `Week 1 Learning.m4a` from the repo if it should not be public:
  ```
  git rm --cached "Week 1 Learning.m4a"
  echo *.m4a>> .gitignore
  git add .gitignore
  git commit -m "Remove audio file from repo"
  git push
  ```
- [ ] Day 2: confirm the four hand-written metrics match the sklearn versions
- [ ] Create `metrics.py` with `mae`, `rmse`, `mape`, `smape`, so they are imported instead of pasted into every notebook

---

## Next steps

### Rest of Week 2 (Days 6 and 7)

Not yet seen. Paste them in to adapt.

### Week 3 (Volve data): likely outline

This is inferred from hints in the plan, so treat it as provisional.

1. **Get the Volve data.** The Equinor Volve dataset is public but large. Check the download size first.
2. **Inspect and clean it** using the Week 1 process: types, dates, units, missing values, shut-ins, sensor errors. Write the decision log again.
3. **Pick one well** and build a clean daily series.
4. **Fit a decline curve** (physics baseline), for example Arps exponential or hyperbolic with `scipy.optimize.curve_fit`.
5. **Model the residual with ML** (actual minus physics), using lag features and walk-forward validation.
6. **Add anomaly detection** on the deviation from the forecast.
7. **Simulate live operation:** step day by day, using only data available up to that day, retraining or recalibrating at intervals.
8. **Report:** MAPE vs the 8% target, recall and precision for anomalies, and the decision log.

---

## Struggles to expect

### Data
- Volve has many wells, mixed measured and allocated values, and wells with long gaps or injection periods. Choose a producer with a long, reasonably continuous history.
- Real shut-ins are longer and messier than 5 days. Gaps of months cannot be interpolated.
- Units and column names may differ from the synthetic data. Check each column before trusting it.
- MAPE breaks on zero-rate days. Decide in advance to exclude flagged shut-ins from scoring, and write it in the log.

### Modeling
- Tree models cannot extrapolate (seen on Day 3). A declining real well makes this worse, which is why the physics part comes first.
- Curve fitting is sensitive to starting values and the fit window. Fitting through shut-ins or rate changes gives meaningless parameters.
- Residual modeling can leak. The physics curve must be fitted only on data up to the forecast date.
- The 4.56% walk-forward result was on smooth synthetic data. Real data will likely score worse. An honest 12% with clear reasons beats a leaky 5%.

### Anomaly detection
- Injected anomalies were large and the baseline clean. Real anomalies are subtler and contaminate the baseline.
- The true anomaly rate is unknown, so contamination must be tuned and justified.
- Real wells have legitimate changes (choke changes, shut-ins) that look like anomalies, which lowers precision.

### Process
- Move reusable code (metrics, feature building, cleaning) into `.py` files and import it.
- Do not commit large data files. Add the Volve data folder to `.gitignore` and document how to download it.
- Run **Restart & Run All** before each commit. Stale notebook state caused the earlier `df is not defined` error.
- Write a shared `load_data()` function so setup cells are not rebuilt every day.

---

## Skills built so far

- Environment and git workflow, including push, remote fix and cleanup
- pandas cleaning and time-series features
- Metrics by hand, and when each one fails
- Leakage awareness and chronological validation
- Walk-forward evaluation and honest reporting of noisy comparisons
- Anomaly detection with a precision/recall trade-off
- Writing decisions down

---

## Commit this file

```
git add PROJECT_LOG.md
git commit -m "Add project log"
git push
```

Inverse crime: if the generator and the twin use the same equations, recovering the parameters is easier than in real life, because the model is exactly right. From Week 6 on, I will add model mismatch, for example a generator VLP slightly different from the twin's, so a calibration that works here is not just an artifact of using the same physics for both.
