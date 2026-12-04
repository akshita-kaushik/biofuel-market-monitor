# Biofuel & Energy Market Monitor

Daily monitoring of feedstock and energy markets relevant to biodiesel:
soybean oil, ULSD/heating oil, Brent, natural gas and corn futures.

**What it does**
- Downloads daily futures prices (Yahoo Finance)
- Calculates a **biodiesel margin proxy** (diesel value minus soybean-oil feedstock cost per gallon) and a soy-oil/Brent ratio
- Weekly changes, 20-day annualised volatility, and **anomaly alerts** (|z| > 3 on daily returns)
- Writes an **Excel report** (summary, prices & spreads, volatility, alerts) and a **Power BI-ready** long-format CSV

**Run**
```
pip install yfinance pandas openpyxl
python monitor.py          # live data
python monitor.py --demo   # offline demo data
```
Schedule it daily (Windows Task Scheduler / cron / Power Automate Desktop) so the report refreshes automatically.

**Next ideas:** add an LLM-written morning summary, EU-specific data (rapeseed oil, UCO, glycerin price indices), Power BI dashboard screenshots.
