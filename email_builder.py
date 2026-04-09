"""
email_builder.py — Build the dark-themed HTML email body.

Embeds all chart images as base64 inline (no external hosting needed).
Returns a (html_string, plain_text_string) tuple.
"""

import base64
import os
from pathlib import Path

SCREENSHOTS_DIR = "screenshots"

# ── Inline image helper ───────────────────────────────────────────────────────

def _img_b64(filename: str) -> str:
    """Return a data-URI base64 string for the given screenshot."""
    path = Path(SCREENSHOTS_DIR) / filename
    if not path.exists():
        return ""
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f"data:image/png;base64,{data}"


# ── Colour palette ────────────────────────────────────────────────────────────

POSITIVE  = "#26a69a"
NEGATIVE  = "#ef5350"
BG_DARK   = "#0d1117"
BG_CARD   = "#161b22"
BG_CARD2  = "#1a1f2b"
TEXT_MAIN = "#e6edf3"
TEXT_MUTE = "#8b949e"
BORDER    = "#30363d"
ACCENT    = "#58a6ff"


def _pct_color(v: float) -> str:
    return POSITIVE if v >= 0 else NEGATIVE


def _arrow(v: float) -> str:
    return "▲" if v >= 0 else "▼"


# ── Sub-section builders ──────────────────────────────────────────────────────

def _scoreboard_html(data: dict) -> str:
    df  = data["df_indices"]
    vix = data["vix"]
    b   = data["breadth"]
    date = data["date"]

    cells = ""
    for _, r in df.iterrows():
        c  = _pct_color(r["pct_change"])
        ar = _arrow(r["pct_change"])
        cells += f"""
        <td style="padding:10px 16px;text-align:center;border-right:1px solid {BORDER};">
          <div style="color:{TEXT_MUTE};font-size:11px;text-transform:uppercase;letter-spacing:1px;">{r['name']}</div>
          <div style="color:{TEXT_MAIN};font-size:17px;font-weight:600;margin:4px 0;">{r['last']:,.2f}</div>
          <div style="color:{c};font-size:13px;">{ar} {r['pct_change']:+.2f}%</div>
        </td>"""

    # VIX cell
    vc = _pct_color(-vix["pct_change"])  # VIX falling is good → green
    cells += f"""
    <td style="padding:10px 16px;text-align:center;border-right:1px solid {BORDER};">
      <div style="color:{TEXT_MUTE};font-size:11px;text-transform:uppercase;letter-spacing:1px;">India VIX</div>
      <div style="color:{TEXT_MAIN};font-size:17px;font-weight:600;margin:4px 0;">{vix['value']:.2f}</div>
      <div style="color:{vc};font-size:13px;">{vix['pct_change']:+.2f}%</div>
    </td>"""

    # A/D cell
    cells += f"""
    <td style="padding:10px 16px;text-align:center;">
      <div style="color:{TEXT_MUTE};font-size:11px;text-transform:uppercase;letter-spacing:1px;">Breadth (N500)</div>
      <div style="color:{POSITIVE};font-size:14px;font-weight:600;margin-top:4px;">▲ {b['advances']}</div>
      <div style="color:{NEGATIVE};font-size:14px;font-weight:600;">▼ {b['declines']}</div>
    </td>"""

    return f"""
    <div style="background:{BG_CARD};border:1px solid {BORDER};border-radius:8px;overflow:hidden;margin-bottom:24px;">
      <table width="100%" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table>
    </div>"""


def _chart_block(img_filename: str, caption: str) -> str:
    src = _img_b64(img_filename)
    if not src:
        return ""
    return f"""
    <div style="margin-bottom:24px;">
      <img src="{src}" style="width:100%;border-radius:8px;border:1px solid {BORDER};" alt="{caption}">
      <p style="color:{TEXT_MUTE};font-size:12px;margin:6px 0 0 4px;">{caption}</p>
    </div>"""


def _charts_2x2(files: list[tuple[str, str]]) -> str:
    """2-column grid for intraday charts."""
    cells = ""
    for fname, cap in files:
        src = _img_b64(fname)
        if not src:
            continue
        cells += f"""
        <td width="50%" style="padding:6px;vertical-align:top;">
          <img src="{src}" style="width:100%;border-radius:6px;border:1px solid {BORDER};" alt="{cap}">
          <p style="color:{TEXT_MUTE};font-size:11px;margin:4px 0 0 2px;">{cap}</p>
        </td>"""
    return f"""
    <div style="margin-bottom:24px;">
      <table width="100%" cellpadding="0" cellspacing="0">
        <tr>{cells}</tr>
      </table>
    </div>"""


def _movers_table(top: list, bottom: list) -> str:
    def rows(lst):
        out = ""
        for m in lst:
            c  = _pct_color(m["pct_change"])
            ar = _arrow(m["pct_change"])
            out += f"""
            <tr style="border-bottom:1px solid {BORDER};">
              <td style="padding:8px 12px;color:{TEXT_MAIN};font-size:13px;">{m['symbol']}</td>
              <td style="padding:8px 12px;color:{TEXT_MAIN};font-size:13px;text-align:right;">{m['last']:,.2f}</td>
              <td style="padding:8px 12px;color:{c};font-size:13px;text-align:right;">{ar} {m['pct_change']:+.2f}%</td>
            </tr>"""
        return out

    header = f"""
    <tr style="background:{BG_CARD2};">
      <th style="padding:8px 12px;color:{TEXT_MUTE};font-size:11px;text-align:left;">Stock</th>
      <th style="padding:8px 12px;color:{TEXT_MUTE};font-size:11px;text-align:right;">Close</th>
      <th style="padding:8px 12px;color:{TEXT_MUTE};font-size:11px;text-align:right;">Change</th>
    </tr>"""

    return f"""
    <div style="margin-bottom:24px;">
      <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;">
        <tr>
          <td width="50%" style="padding-right:12px;vertical-align:top;">
            <div style="color:{POSITIVE};font-size:13px;font-weight:600;margin-bottom:8px;">🏆 Top Gainers (Nifty 50)</div>
            <table width="100%" cellpadding="0" cellspacing="0"
                   style="background:{BG_CARD};border:1px solid {BORDER};border-radius:8px;overflow:hidden;border-collapse:collapse;">
              {header}{rows(top)}
            </table>
          </td>
          <td width="50%" style="padding-left:12px;vertical-align:top;">
            <div style="color:{NEGATIVE};font-size:13px;font-weight:600;margin-bottom:8px;">📉 Top Losers (Nifty 50)</div>
            <table width="100%" cellpadding="0" cellspacing="0"
                   style="background:{BG_CARD};border:1px solid {BORDER};border-radius:8px;overflow:hidden;border-collapse:collapse;">
              {header}{rows(bottom)}
            </table>
          </td>
        </tr>
      </table>
    </div>"""


def _section_header(title: str) -> str:
    return f"""
    <div style="border-left:3px solid {ACCENT};padding-left:12px;margin:28px 0 14px;">
      <span style="color:{TEXT_MAIN};font-size:15px;font-weight:600;">{title}</span>
    </div>"""


# ── Main builder ──────────────────────────────────────────────────────────────

def build_email(data: dict, narrative: str) -> tuple[str, str]:
    """
    Returns (html_body, plain_text).
    """
    date = data["date"]

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Daily Market Briefing — {date}</title>
</head>
<body style="margin:0;padding:0;background:{BG_DARK};font-family:'Inter',Arial,sans-serif;color:{TEXT_MAIN};">
<table width="100%" cellpadding="0" cellspacing="0" style="background:{BG_DARK};padding:20px 0;">
<tr><td align="center">
<table width="700" cellpadding="0" cellspacing="0" style="max-width:700px;width:100%;">

  <!-- HEADER -->
  <tr><td style="background:{BG_CARD};border:1px solid {BORDER};border-radius:12px 12px 0 0;padding:24px 28px 20px;">
    <div style="font-size:11px;color:{TEXT_MUTE};text-transform:uppercase;letter-spacing:2px;margin-bottom:6px;">Daily Market Briefing</div>
    <div style="font-size:24px;font-weight:700;color:{TEXT_MAIN};">📊 Indian Markets — {date}</div>
  </td></tr>

  <!-- BODY -->
  <tr><td style="background:{BG_DARK};border:1px solid {BORDER};border-top:none;border-radius:0 0 12px 12px;padding:24px 28px;">

    <!-- 1. NARRATIVE -->
    <div style="background:{BG_CARD};border:1px solid {BORDER};border-radius:8px;padding:18px 20px;margin-bottom:24px;">
      <div style="color:{ACCENT};font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;">Market Overview</div>
      <p style="margin:0;color:{TEXT_MAIN};font-size:14px;line-height:1.7;">{narrative}</p>
    </div>

    <!-- 2. SCOREBOARD -->
    {_section_header("📈 Scoreboard")}
    {_scoreboard_html(data)}

    <!-- 3. INDEX BAR CHART -->
    {_section_header("📊 Index Performance")}
    {_chart_block("index_bar_chart.png", "Daily % change across major indices")}

    <!-- 4. HEATMAP Nifty50 -->
    {_section_header("🗺️ Nifty 50 Heatmap")}
    {_chart_block("heatmap_nifty50.png", "Nifty 50 constituent performance heatmap")}

    <!-- 5. SECTOR BAR CHART -->
    {_section_header("🏭 Sector Performance")}
    {_chart_block("sector_bar_chart.png", "Daily % change across NSE sectors")}

    <!-- 6. TOP / BOTTOM MOVERS -->
    {_section_header("🏆 Nifty 50 Movers")}
    {_movers_table(data['top_movers'], data['bottom_movers'])}

    <!-- 7. INTRADAY CHARTS -->
    {_section_header("📈 Intraday Charts")}
    {_charts_2x2([
        ("nifty50.png",     "Nifty 50 intraday"),
        ("niftyjr.png",     "Nifty Next 50 intraday"),
        ("midcap150.png",   "Midcap 150 intraday"),
        ("smallcap100.png", "Smallcap 100 intraday"),
    ])}

    <!-- 8. HEATMAP NiftyJr -->
    {_section_header("🗺️ Nifty Next 50 Heatmap")}
    {_chart_block("heatmap_niftyjr.png", "Nifty Next 50 constituent performance heatmap")}

    <!-- FOOTER -->
    <div style="border-top:1px solid {BORDER};margin-top:32px;padding-top:16px;text-align:center;">
      <p style="color:{TEXT_MUTE};font-size:11px;margin:0;">
        This report is auto-generated for personal use only. Data sourced from NSE India &amp; TradingView.<br>
        Not financial advice.
      </p>
    </div>

  </td></tr>
</table>
</td></tr>
</table>
</body>
</html>"""

    # Plain text fallback
    df_idx = data["df_indices"]
    idx_txt = "\n".join(
        f"  {r['name']}: {r['last']:,.2f} ({r['pct_change']:+.2f}%)"
        for _, r in df_idx.iterrows()
    )
    b = data["breadth"]
    vix = data["vix"]

    plain = f"""Daily Market Briefing — {date}
{'='*50}

{narrative}

INDICES
{idx_txt}

BREADTH (Nifty 500)
  Advances: {b['advances']}  |  Declines: {b['declines']}  |  A/D: {b['ad_ratio']}

INDIA VIX: {vix['value']:.2f} ({vix['pct_change']:+.2f}%)

TOP GAINERS (Nifty 50)
{chr(10).join(f"  {m['symbol']}: {m['pct_change']:+.2f}%" for m in data['top_movers'])}

TOP LOSERS (Nifty 50)
{chr(10).join(f"  {m['symbol']}: {m['pct_change']:+.2f}%" for m in data['bottom_movers'])}

---
Auto-generated. Not financial advice.
"""
    return html, plain
