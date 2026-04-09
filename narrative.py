"""
narrative.py — Generate the 30-second market summary using Google Gemini.

Builds a structured data prompt from market_data output and returns a
2-3 sentence narrative paragraph for the email header.
"""

import os
import google.generativeai as genai


def _build_prompt(data: dict) -> str:
    """Convert market data dict into a structured text prompt."""
    df_idx = data["df_indices"]
    df_sec = data["df_sectors"]
    vix    = data["vix"]
    b      = data["breadth"]
    top    = data["top_movers"]
    bot    = data["bottom_movers"]
    date   = data["date"]

    # Index summary
    idx_lines = "\n".join(
        f"  {r['name']}: {r['last']:,.2f}  ({r['pct_change']:+.2f}%)"
        for _, r in df_idx.iterrows()
    )

    # Sector summary (top 3 and bottom 1)
    top_sectors = df_sec.head(3)
    bot_sectors = df_sec.tail(1)
    sector_top = ", ".join(
        f"{r['name']} ({r['pct_change']:+.2f}%)"
        for _, r in top_sectors.iterrows()
    )
    sector_lag = ", ".join(
        f"{r['name']} ({r['pct_change']:+.2f}%)"
        for _, r in bot_sectors.iterrows()
    )

    # Movers
    top_str = ", ".join(f"{m['symbol']} ({m['pct_change']:+.2f}%)" for m in top)
    bot_str = ", ".join(f"{m['symbol']} ({m['pct_change']:+.2f}%)" for m in bot)

    prompt = f"""
You are a concise Indian equity market analyst writing the opening paragraph (strictly 2–3 sentences, ~60–80 words) for a daily end-of-day email report aimed at a retail investor.

Today is {date}. Write in a professional but approachable tone. Focus on:
1. Overall market direction and magnitude
2. Breadth (how broad/narrow the move was)
3. Key sector leader and any notable laggard
4. One notable macro signal (VIX or specific movers)

Do NOT use bullet points. Write flowing prose only.

=== MARKET DATA ===
Major Indices (close, % change):
{idx_lines}

Advance / Decline (Nifty 500 universe):
  Advances: {b['advances']}  |  Declines: {b['declines']}  |  Unchanged: {b['unchanged']}
  A/D Ratio: {b['ad_ratio']}

India VIX: {vix['value']:.2f} ({vix['pct_change']:+.2f}%)

Top 3 sectors: {sector_top}
Lagging sector: {sector_lag}

Top 5 Nifty50 stocks: {top_str}
Bottom 5 Nifty50 stocks: {bot_str}
""".strip()

    return prompt


def generate_narrative(data: dict) -> str:
    """
    Call Gemini Flash to produce a 60–80 word market narrative.
    Falls back to a rule-based summary if the API key is missing.
    """
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        return _fallback_narrative(data)

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.0-flash")

    prompt = _build_prompt(data)
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"⚠ Gemini API error: {e} — using fallback narrative")
        return _fallback_narrative(data)


def _fallback_narrative(data: dict) -> str:
    """Rule-based 2-sentence fallback when Gemini is unavailable."""
    df_idx = data["df_indices"]
    b      = data["breadth"]
    vix    = data["vix"]
    date   = data["date"]

    nifty = df_idx[df_idx["name"] == "Nifty 50"]
    pct   = nifty.iloc[0]["pct_change"] if not nifty.empty else 0
    direction = "rallied" if pct >= 0 else "declined"
    breadth_word = "broad-based" if b["ad_ratio"] >= 1.5 else "selective"
    vix_word = "fell" if vix["pct_change"] < 0 else "rose"

    return (
        f"Indian equity markets {direction} on {date} with Nifty 50 moving "
        f"{pct:+.2f}% in a {breadth_word} session "
        f"({b['advances']} advances vs {b['declines']} declines). "
        f"India VIX {vix_word} {vix['pct_change']:+.2f}% to {vix['value']:.2f}, "
        f"reflecting {'reduced' if vix['pct_change'] < 0 else 'increased'} market volatility."
    )


if __name__ == "__main__":
    from market_data import fetch_all_data
    data = fetch_all_data()
    print(generate_narrative(data))
