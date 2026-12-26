"""Weekly mandi price forecasting: last-price baseline vs SARIMA vs LightGBM.
Usage: python forecast.py [data_folder_or_file]   (no argument = SYNTHETIC demo data)
The CSV files must hold one crop and one market."""
import csv, json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from lightgbm import LGBMRegressor
from statsmodels.tsa.statespace.sarimax import SARIMAX
warnings.filterwarnings("ignore")
H = 4

def load(path=None):
    if path is None:
        rng = np.random.default_rng(42)
        idx = pd.date_range("2020-01-05", periods=312, freq="W")
        noise = np.zeros(len(idx))
        for i in range(1, len(idx)):
            noise[i] = 0.8 * noise[i-1] + rng.normal(0, 0.12)
        season = 0.3 * np.sin(2*np.pi*idx.dayofyear/365.25)
        return pd.Series(np.exp(7.3 + season + noise), idx), "SYNTHETIC demo data"
    p = Path(path)
    files = sorted(p.glob("*.csv")) if p.is_dir() else [p]
    if not files:
        raise SystemExit(f"No CSV files in {path}")
    df = pd.concat([read_report(f) for f in files], ignore_index=True)
    for c in ("Market", "Commodity", "Variety"):
        if c in df.columns and df[c].nunique() > 1:
            print(f"Warning: several values in {c}: {sorted(df[c].dropna().unique())}")
    def col(key):
        for c in df.columns:
            if key in str(c).lower():
                return c
        raise SystemExit(f"No '{key}' column in {list(df.columns)}")
    dates = pd.to_datetime(df[col("date")], dayfirst=True, format="mixed")
    price = pd.to_numeric(df[col("modal")].astype(str).str.replace(",", ""), errors="coerce")
    s = pd.Series(price.values, dates).sort_index()
    weekly = s[s > 0].resample("W").median()
    missing = int(weekly.isna().sum())
    print(f"{len(files)} file(s), {len(s)} rows, {len(weekly)} weeks, {missing} without prices")
    return weekly.ffill(), f"Agmarknet export ({p.name})"   # ffill only: no future values

def read_report(path):
    """Read one export, skipping any title rows above the column headings."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.reader(f)):
            text = " ".join(row).lower()
            if "modal" in text and "date" in text and len([c for c in row if c]) > 1:
                return pd.read_csv(path, skiprows=i, encoding="utf-8-sig")
    raise SystemExit(f"No heading row with date and modal price in {path}")

def fourier(idx):
    t = 2*np.pi*idx.dayofyear.to_numpy()/365.25
    return np.column_stack([np.sin(t), np.cos(t)])

def future_index(s):
    return pd.date_range(s.index[-1], periods=H+1, freq="W")[1:]

def naive(s):
    return np.repeat(s.iloc[-1], H)

def sarima(s):
    m = SARIMAX(np.log(s), exog=fourier(s.index), order=(2, 0, 1), trend="c").fit(disp=False)
    return np.exp(m.forecast(H, exog=fourier(future_index(s))).to_numpy())

def lgbm(s):
    y = np.log(s)
    X = pd.DataFrame({f"lag{k}": y.shift(k) - y for k in (1, 2, 3, 4, 8, 12)})
    X["level"] = y
    X["sin"], X["cos"] = fourier(s.index).T
    out = []
    for h in range(1, H+1):          # one model per horizon
        target = y.shift(-h) - y
        ok = target.notna() & X.notna().all(axis=1)
        m = LGBMRegressor(n_estimators=150, learning_rate=0.03, num_leaves=7, verbose=-1)
        m.fit(X[ok], target[ok])
        out.append(np.exp(y.iloc[-1] + m.predict(X.iloc[[-1]])[0]))
    return np.array(out)

MODELS = {"naive": naive, "sarima": sarima, "lightgbm": lgbm}

def backtest(s, folds=12):
    """Rolling origin: each fold trains only on data before the weeks it predicts."""
    err = {n: 0.0 for n in MODELS}; total = 0.0
    for i in range(folds, 0, -1):
        cut = len(s) - i*H
        actual = s.iloc[cut:cut+H].to_numpy(); total += actual.sum()
        for n, f in MODELS.items():
            err[n] += np.abs(f(s.iloc[:cut]) - actual).sum()
    return {n: round(100*e/total, 2) for n, e in err.items()}

if __name__ == "__main__":
    s, source = load(sys.argv[1] if len(sys.argv) > 1 else None)
    if len(s) < 120:
        raise SystemExit(f"Need at least 120 weeks of prices, found {len(s)}. Add more years to the data folder.")
    scores = backtest(s)
    best = min(scores, key=scores.get)
    result = {"source": source, "unit": "Rs/quintal", "wape_percent": scores, "best_model": best,
              "last_price": round(float(s.iloc[-1])), "last_date": str(s.index[-1].date()),
              "forecast": [{"week": str(d.date()), "price": round(float(p))}
                           for d, p in zip(future_index(s), MODELS[best](s))]}
    with open("forecast.json", "w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))
