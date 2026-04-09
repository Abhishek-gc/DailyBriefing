"""
chart_gen.py — Generate all chart images needed for the daily email.

Produces:
  screenshots/nifty50.png          – TradingView intraday chart
  screenshots/niftyjr.png
  screenshots/midcap150.png
  screenshots/smallcap100.png
  screenshots/heatmap_nifty50.png  – TradingView heatmap
  screenshots/heatmap_niftyjr.png
  screenshots/index_bar_chart.png  – Plotly % change bar
  screenshots/sector_bar_chart.png
"""

import os
import asyncio
import pandas as pd
import plotly.graph_objects as go
from playwright.async_api import async_playwright

SCREENSHOTS_DIR = "screenshots"
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

# ── TradingView URLs ──────────────────────────────────────────────────────────

TV_CHARTS = {
    "nifty50":         "https://www.tradingview.com/chart/?symbol=NSE:NIFTY&theme=dark",
    "niftyjr":         "https://www.tradingview.com/chart/?symbol=NSE:NIFTYJR&theme=dark",
    "midcap150":       "https://www.tradingview.com/chart/?symbol=NSE:NIFTYMIDCAP150&theme=dark",
    "smallcap100":     "https://www.tradingview.com/chart/?symbol=NSE:CNXSMALLCAP&theme=dark",
    "heatmap_nifty50": "https://www.tradingview.com/heatmap/stock/?theme=dark#%7B%22dataSource%22%3A%22NIFTY50%22%7D",
    "heatmap_niftyjr": "https://www.tradingview.com/heatmap/stock/?theme=dark#%7B%22dataSource%22%3A%22NIFTYJR%22%7D",
}


async def _capture_tradingview():
    """Playwright: screenshot TradingView charts & heatmaps."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=["--no-sandbox"])
        for name, url in TV_CHARTS.items():
            out = f"{SCREENSHOTS_DIR}/{name}.png"
            # skip if already captured today (GitHub Actions: fresh runner always captures)
            page = await browser.new_page(viewport={"width": 1920, "height": 1080})
            try:
                await page.goto(url, timeout=40_000)
                await page.wait_for_selector(".chart-container", timeout=20_000)
            except Exception:
                print(f"⚠ timeout on {name}, continuing anyway")
            await asyncio.sleep(5)

            chart = await page.query_selector(".chart-container")
            if chart:
                box = await chart.bounding_box()
                await page.screenshot(
                    path=out,
                    clip={"x": box["x"], "y": box["y"],
                          "width": box["width"], "height": box["height"]},
                )
                print(f"✓ {name}  [{int(box['width'])}×{int(box['height'])}]")
            else:
                await page.screenshot(path=out)
                print(f"✓ {name} (full-page fallback)")

            await page.close()
        await browser.close()


def capture_tradingview():
    asyncio.run(_capture_tradingview())


# ── Plotly Bar Charts ─────────────────────────────────────────────────────────

_BAR_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="#0d1117",
    plot_bgcolor="#0d1117",
    font=dict(family="Inter, sans-serif", color="#e6edf3"),
    margin=dict(t=60, b=50, l=50, r=30),
    xaxis=dict(showgrid=False),
    yaxis=dict(
        zeroline=True,
        zerolinecolor="#444",
        gridcolor="#1f2937",
    ),
)


def _color(val: float) -> str:
    return "#26a69a" if val >= 0 else "#ef5350"


def build_bar_chart(df: pd.DataFrame, title: str, out_path: str):
    """
    df must have columns: name, pct_change
    Saves a dark-themed Plotly bar chart to out_path.
    """
    df = df.copy()
    df["color"] = df["pct_change"].apply(_color)
    df["label"] = df["pct_change"].apply(lambda x: f"{x:+.2f}%")

    fig = go.Figure(
        go.Bar(
            x=df["name"],
            y=df["pct_change"],
            text=df["label"],
            textposition="outside",
            marker_color=df["color"],
            cliponaxis=False,
        )
    )
    fig.update_layout(
        title=dict(text=title, font=dict(size=16)),
        yaxis_title="Change (%)",
        showlegend=False,
        **_BAR_LAYOUT,
    )
    # add zero-line annotation for clarity
    fig.add_hline(y=0, line_color="#555", line_width=1)

    fig.write_image(out_path, width=1000, height=500, scale=2)
    print(f"✓ {out_path}")


def generate_all_charts(df_indices: pd.DataFrame, df_sectors: pd.DataFrame, date: str):
    """
    Full pipeline:
      1. TradingView screenshots
      2. Index bar chart
      3. Sector bar chart
    """
    # TradingView
    print("\n📸 Capturing TradingView charts …")
    capture_tradingview()

    # Plotly charts
    print("\n📊 Generating Plotly charts …")
    build_bar_chart(
        df_indices,
        f"Index Performance — {date}",
        f"{SCREENSHOTS_DIR}/index_bar_chart.png",
    )
    build_bar_chart(
        df_sectors,
        f"Sector Performance — {date}",
        f"{SCREENSHOTS_DIR}/sector_bar_chart.png",
    )
    print("✅ All charts ready.")


if __name__ == "__main__":
    from market_data import fetch_all_data
    data = fetch_all_data()
    generate_all_charts(data["df_indices"], data["df_sectors"], data["date"])
