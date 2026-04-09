"""
main.py — Daily Market Briefing orchestrator.

Run locally:
    python main.py

Steps:
    1. Fetch market data (NSE via jugaad_data)
    2. Generate charts (Playwright + Plotly)
    3. Generate LLM narrative (Gemini)
    4. Build dark-themed HTML email
    5. Send via Gmail SMTP
"""

import datetime
from market_data  import fetch_all_data
from chart_gen    import generate_all_charts
from narrative    import generate_narrative
from email_builder import build_email
from email_sender  import send_email


def run():
    print("=" * 55)
    print(f"  Daily Market Briefing — {datetime.date.today()}")
    print("=" * 55)

    # ── Step 1: Data ─────────────────────────────────────────────
    print("\n📡 Fetching market data …")
    data = fetch_all_data()
    print(f"   ✓ {len(data['df_indices'])} indices, "
          f"{len(data['df_sectors'])} sectors, "
          f"A/D {data['breadth']['advances']}/{data['breadth']['declines']}")

    # ── Step 2: Charts ───────────────────────────────────────────
    print("\n📊 Generating charts …")
    generate_all_charts(data["df_indices"], data["df_sectors"], data["date"])

    # ── Step 3: Narrative ────────────────────────────────────────
    print("\n✍️  Generating narrative …")
    narrative = generate_narrative(data)
    print(f"\n   Narrative:\n   {narrative}\n")

    # ── Step 4: Build email ──────────────────────────────────────
    print("🔨 Building email …")
    html, plain = build_email(data, narrative)

    # ── Step 5: Send ─────────────────────────────────────────────
    nifty50 = data["df_indices"][data["df_indices"]["name"] == "Nifty 50"]
    pct     = nifty50.iloc[0]["pct_change"] if not nifty50.empty else 0
    arrow   = "▲" if pct >= 0 else "▼"
    subject = f"📊 Daily Market Briefing — {data['date']}  |  Nifty {arrow} {pct:+.2f}%"

    print(f"\n{subject}")
    send_email(subject, html, plain)

    print("\n🎉 Done!")


if __name__ == "__main__":
    run()
