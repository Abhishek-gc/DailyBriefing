"""
test_pipeline.py — Run the full briefing logic BUT skip the email send.
The result is saved as 'test_output.html' for local viewing.
"""

import os
from market_data  import fetch_all_data
from chart_gen    import generate_all_charts
from narrative    import generate_narrative
from email_builder import build_email

def run_test():
    print("🚀 Starting Local Pipeline Test (No Email Sending)...")
    
    # 1. Data
    print("\n📡 Phase 1: Fetching Market Data...")
    data = fetch_all_data()
    print(f"   ✓ Data fetched for {data['date']}")

    # 2. Charts
    print("\n📊 Phase 2: Generating Charts (this might take a minute)...")
    generate_all_charts(data["df_indices"], data["df_sectors"], data["date"])

    # 3. Narrative
    print("\n✍️  Phase 3: Generating LLM Narrative...")
    narrative = generate_narrative(data)
    print(f"\n--- GENTRATED NARRATIVE ---\n{narrative}\n---------------------------")

    # 4. Email Build
    print("\n🔨 Phase 4: Building Email Template...")
    html, _ = build_email(data, narrative)

    # 5. Save locally instead of sending
    with open("test_output.html", "w", encoding="utf-8") as f:
        f.write(html)
    
    print("\n✅ TEST COMPLETE!")
    print(f"👉 Open '{os.path.abspath('test_output.html')}' in your browser to see the result.")

if __name__ == "__main__":
    run_test()
