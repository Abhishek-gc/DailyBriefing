"""
market_data.py — Fetch all market data from NSE via jugaad_data.

Returns a structured dict with everything the email needs:
  - index performance (Nifty50, NiftyJr, Midcap, Smallcap, BankNifty)
  - sectoral performance
  - advance/decline breadth
  - India VIX
  - top/bottom movers in Nifty50
"""

import datetime
import pandas as pd
from jugaad_data.nse import NSELive

# ── Index & Sector Mappings ──────────────────────────────────────────────────

MAJOR_INDICES = {
    "Nifty 50":     "NIFTY 50",
    "Next 50":      "NIFTY NEXT 50",
    "Bank Nifty":   "NIFTY BANK",
    "Midcap 150":   "NIFTY MIDCAP 150",
    "Smallcap 250": "NIFTY SMALLCAP 250",
}

SECTORS = {
    "Auto":      "NIFTY AUTO",
    "Bank":      "NIFTY BANK",
    "Financial": "NIFTY FINANCIAL SERVICES",
    "FMCG":      "NIFTY FMCG",
    "IT":        "NIFTY IT",
    "Media":     "NIFTY MEDIA",
    "Metal":     "NIFTY METAL",
    "Pharma":    "NIFTY PHARMA",
    "PSU Bank":  "NIFTY PSU BANK",
    "Realty":    "NIFTY REALTY",
    "Energy":    "NIFTY ENERGY",
    "Infra":     "NIFTY INFRA",
}


def _safe_float(val, default=0.0):
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def _safe_int(val, default=0):
    try:
        return int(val)
    except (TypeError, ValueError):
        return default


def fetch_all_data() -> dict:
    """Fetch and structure all market data for the daily briefing."""
    n = NSELive()
    today = datetime.date.today().strftime("%d-%b-%Y")

    # ── 1. All indices data ──────────────────────────────────────────────────
    raw = n.all_indices()
    df_all = pd.DataFrame(raw["data"])

    # ── helper: look up index row ────────────────────────────────────────────
    def find_index(symbol: str) -> pd.Series | None:
        row = df_all[df_all["indexSymbol"] == symbol]
        if row.empty:
            row = df_all[df_all["index"] == symbol]
        return row.iloc[0] if not row.empty else None

    # ── 2. Major indices ─────────────────────────────────────────────────────
    index_rows = []
    for label, symbol in MAJOR_INDICES.items():
        r = find_index(symbol)
        if r is not None:
            index_rows.append({
                "name":       label,
                "last":       _safe_float(r["last"]),
                "change":     _safe_float(r["variation"]),
                "pct_change": _safe_float(r["percentChange"]),
                "open":       _safe_float(r["open"]),
                "high":       _safe_float(r["high"]),
                "low":        _safe_float(r["low"]),
                "prev_close": _safe_float(r["previousClose"]),
            })
    df_indices = pd.DataFrame(index_rows)

    # ── 3. Sectoral performance ──────────────────────────────────────────────
    sector_rows = []
    for label, symbol in SECTORS.items():
        r = find_index(symbol)
        if r is not None:
            sector_rows.append({
                "name":       label,
                "last":       _safe_float(r["last"]),
                "pct_change": _safe_float(r["percentChange"]),
            })
    df_sectors = pd.DataFrame(sector_rows).sort_values("pct_change", ascending=False)

    # ── 4. Advance / Decline (from NIFTY 500 for broad market) ───────────────
    r500 = find_index("NIFTY 500")
    adv = _safe_int(r500["advances"]) if r500 is not None else 0
    dec = _safe_int(r500["declines"]) if r500 is not None else 0
    unc = _safe_int(r500["unchanged"]) if r500 is not None else 0
    breadth = {
        "advances":  adv,
        "declines":  dec,
        "unchanged": unc,
        "ad_ratio":  round(adv / dec, 2) if dec > 0 else float("inf"),
    }

    # ── 5. India VIX ─────────────────────────────────────────────────────────
    rv = find_index("INDIA VIX")
    vix = {
        "value":      _safe_float(rv["last"])         if rv is not None else 0,
        "change":     _safe_float(rv["variation"])    if rv is not None else 0,
        "pct_change": _safe_float(rv["percentChange"])if rv is not None else 0,
    }

    # ── 6. Top / Bottom movers in Nifty 50 ──────────────────────────────────
    top_movers = []
    bottom_movers = []
    try:
        nifty_data = n.live_index("NIFTY 50")
        stocks = nifty_data.get("data", [])
        stock_list = [
            {
                "symbol":     s["symbol"],
                "last":       _safe_float(s.get("lastPrice", 0)),
                "pct_change": _safe_float(s.get("pChange", 0)),
                "change":     _safe_float(s.get("change", 0)),
            }
            for s in stocks
            if s.get("symbol") and s.get("symbol") != "NIFTY 50"
        ]
        stock_df = pd.DataFrame(stock_list).sort_values("pct_change", ascending=False)
        top_movers    = stock_df.head(5).to_dict("records")
        bottom_movers = stock_df.tail(5).sort_values("pct_change").to_dict("records")
    except Exception as e:
        print(f"⚠ Could not fetch Nifty50 constituents: {e}")

    # ── 7. Nifty 50 quick stats ──────────────────────────────────────────────
    r50 = find_index("NIFTY 50")
    nifty50_stats = {
        "advances": _safe_int(r50["advances"]) if r50 is not None else 0,
        "declines": _safe_int(r50["declines"]) if r50 is not None else 0,
    }

    return {
        "date":          today,
        "df_all":        df_all,
        "df_indices":    df_indices,
        "df_sectors":    df_sectors,
        "breadth":       breadth,
        "vix":           vix,
        "top_movers":    top_movers,
        "bottom_movers": bottom_movers,
        "nifty50_stats": nifty50_stats,
    }


if __name__ == "__main__":
    data = fetch_all_data()
    print(f"Date: {data['date']}")
    print(f"\n📊 Major Indices:\n{data['df_indices'].to_string(index=False)}")
    print(f"\n📈 Sectors:\n{data['df_sectors'].to_string(index=False)}")
    print(f"\n📊 Breadth: {data['breadth']}")
    print(f"\n📉 VIX: {data['vix']}")
    print(f"\n🏆 Top 5: {data['top_movers']}")
    print(f"\n📉 Bottom 5: {data['bottom_movers']}")
