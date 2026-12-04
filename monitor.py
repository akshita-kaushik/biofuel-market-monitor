"""Biofuel & Energy Market Monitor
Pulls daily prices for feedstock and energy futures, computes spreads, returns,
rolling volatility and anomaly flags, and writes an Excel report + Power BI-ready CSV.

  pip install yfinance pandas openpyxl
  python monitor.py              # live data from Yahoo Finance
  python monitor.py --demo       # synthetic data (offline)
"""
import argparse, numpy as np, pandas as pd

TICKERS = {  # Yahoo Finance continuous futures
    "ZL=F": "Soybean Oil (USc/lb)",
    "HO=F": "ULSD / Heating Oil (USD/gal)",
    "BZ=F": "Brent Crude (USD/bbl)",
    "NG=F": "Natural Gas (USD/MMBtu)",
    "ZC=F": "Corn (USc/bu)",
}

def load(demo, period="2y"):
    if demo:
        idx = pd.bdate_range(end=pd.Timestamp.today(), periods=500)
        rng = np.random.default_rng(42); base = [50, 2.5, 80, 3, 450]
        return pd.DataFrame({t: b*np.exp(np.cumsum(rng.normal(0, .018, len(idx))))
                             for t, b in zip(TICKERS, base)}, index=idx)
    import yfinance as yf
    df = yf.download(list(TICKERS), period=period, progress=False)["Close"]
    return df.dropna(how="all").ffill()

def analyse(px):
    out = px.rename(columns=TICKERS)
    # Biodiesel margin proxy (board crush style): diesel value vs soybean-oil feedstock
    # 1 gal biodiesel ~ 7.5 lb soybean oil; ZL quoted in USc/lb
    out["Biodiesel margin proxy (USD/gal)"] = px["HO=F"] - px["ZL=F"]/100*7.5
    out["Soy oil / Brent ratio"] = (px["ZL=F"]/100*7.5) / (px["BZ=F"]/42)
    ret = out.pct_change()
    vol = ret.rolling(20).std()*np.sqrt(252)
    z = (ret - ret.rolling(60).mean()) / ret.rolling(60).std()
    alerts = (z.abs() > 3).stack().reset_index()
    alerts.columns = ["date", "series", "alert"]; alerts = alerts[alerts.alert]
    alerts["daily_return"] = [ret.loc[d, s] for d, s in zip(alerts.date, alerts.series)]
    return out, ret, vol, alerts.drop(columns="alert")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--demo", action="store_true"); a = ap.parse_args()
    px = load(a.demo); out, ret, vol, alerts = analyse(px)
    last = out.iloc[-1]; wk = out.iloc[-6]
    summary = pd.DataFrame({"Latest": last, "1W change %": (last/wk-1)*100,
                            "20D vol (ann.) %": vol.iloc[-1]*100}).round(2)
    with pd.ExcelWriter("market_report.xlsx") as x:
        summary.to_excel(x, "Summary"); out.to_excel(x, "Prices & spreads")
        vol.to_excel(x, "Volatility"); alerts.to_excel(x, "Alerts", index=False)
    out.reset_index().melt(id_vars=out.index.name or "index", var_name="series",
                           value_name="value").to_csv("powerbi_long.csv", index=False)
    print(summary.to_string()); print(f"\n{len(alerts)} anomaly alerts. Files: market_report.xlsx, powerbi_long.csv")

if __name__ == "__main__":
    main()
