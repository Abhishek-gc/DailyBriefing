# Daily Market Briefing — Roadmap

> Build an automated, story-driven daily email that covers Indian market activity, triggered after market close (5 PM IST).

---

## Current State

The V1 pipeline skeleton is on `feature/email-pipeline`:

| File | Purpose | Status |
|---|---|---|
| `market_data.py` | Fetch NSE data (indices, sectors, A/D, VIX, movers) | ✅ Written, untested |
| `chart_gen.py` | TradingView screenshots + Plotly bar charts | ✅ Written, untested |
| `narrative.py` | Gemini Flash 30-sec summary + rule-based fallback | ✅ Written, untested |
| `email_builder.py` | Dark HTML email with base64-inline images | ✅ Written, untested |
| `email_sender.py` | Gmail SMTP via App Password | ✅ Written, untested |
| `main.py` | Pipeline orchestrator | ✅ Written, untested |
| `.github/workflows/daily_briefing.yml` | GitHub Actions schedule (Mon–Fri 4:05 PM IST) | ✅ Written |

---

## Milestone 1 — Validate Existing Pipeline

> Goal: Run the pipeline end-to-end locally and fix anything broken.

### Steps

1. **Install dependencies locally**
   - `pip install -r requirements.txt`
   - `playwright install chromium`

2. **Test `market_data.py` standalone**
   - Run `python market_data.py`
   - Verify: indices, sectors, breadth, VIX, top/bottom movers all populate correctly
   - Fix any `jugaad_data` API quirks (field names, None handling)

3. **Test `chart_gen.py` standalone**
   - Run `python chart_gen.py` (requires market_data)
   - Verify all 8 images appear in `screenshots/`
   - Check: TradingView captures render properly (no cookie banners, no empty charts)
   - Check: Plotly bar charts have correct colors, labels, dark theme

4. **Test `narrative.py` standalone**
   - Run without `GEMINI_API_KEY` → verify fallback text is coherent
   - Run with `GEMINI_API_KEY` → verify LLM output stays 2–3 sentences, professional tone
   - Tune the prompt if needed

5. **Test `email_builder.py` — visual inspection**
   - Save the HTML output to a file, open it in a browser
   - Check: dark theme renders, scoreboard looks correct, images load, tables align
   - Test in Gmail web (send to yourself) — email clients strip some CSS

6. **Test `email_sender.py`**
   - Set up Gmail App Password (requires 2FA)
   - Send a test email
   - Verify delivery and formatting

7. **Full `main.py` end-to-end**
   - Run `python main.py` with all env vars set
   - Receive the email, review every section

---

## Milestone 2 — Content Improvements

> Goal: Add the data sections that make the report actually useful.

### 2a. FII-DII Flows
- Fetch FII/DII daily net buy/sell data from `jugaad_data` or NSE website
- Generate a simple horizontal bar chart (FII green/red bar, DII green/red bar)
- Add section to email template between "Movers" and "Intraday Charts"
- Add one-line context: "FIIs turned net buyers after X sessions of selling"

### 2b. Advance-Decline Visualization
- Data is already in `df_all` — just needs a chart
- Create a stacked horizontal bar or donut chart showing advances vs declines
- Add to the scoreboard section or as its own section

### 2c. Sectoral Deep Dive — Top/Bottom 5 Stocks per Sector
- For each sector index, fetch constituents via `NSELive.live_index()`
- Sort by % change, pick top 5 and bottom 5
- Display as compact tables grouped by sector
- Start with 3–4 key sectors (Bank, IT, Auto, Pharma) rather than all 12

### 2d. India VIX Contextual Section
- Already have the data — just needs a dedicated visual section
- Show current value, change, and a one-sentence interpretation
- e.g., "VIX collapsed 20% — hedging demand dropped sharply, suggests confidence returning"

---

## Milestone 3 — Narrative & Storytelling

> Goal: Transform the email from a data dump into a story.

### 3a. Refine the LLM Prompt
- Iterate on the Gemini prompt to produce more natural, insightful summaries
- Add context like: what VIX movement means, whether the rally is narrow or broad
- Test across different market days (green days, red days, flat days, mixed days)

### 3b. Section-Level Captions
- Add 1-line LLM-generated captions below each chart
- e.g., under sector chart: "Banking led at +5.2%, driven by HDFC and ICICI re-rating"
- Can batch these into a single LLM call with structured output

### 3c. "Key Events / Triggers" Section (Stretch)
- Use a news API (Google News RSS, NewsAPI, or similar) to fetch top 5 market headlines
- Pass them to Gemini to summarize into 3–5 bullet points
- Add as a "What Moved Markets" section

---

## Milestone 4 — Polish & UX

> Goal: Make the email look and feel premium.

### 4a. Email Template Refinements
- Test across email clients (Gmail web, Gmail app, Apple Mail, Outlook)
- Fix any rendering issues (table widths, image scaling on mobile)
- Add responsive width for mobile (max-width on outer table)

### 4b. Performance Numbers Formatting
- Format large numbers: ₹55,461 not 55461.45
- Use proper currency symbols and comma separators
- Consistent decimal places

### 4c. Weekly / Monthly Context Row
- Add a small row showing Nifty50 returns: 1D | 1W | 1M | 3M | YTD
- Data available in `df_all` (`perChange30d`, `perChange365d`, etc.)

### 4d. Global Cues Section
- Fetch US (S&P 500, Nasdaq), Asia (Nikkei, Hang Seng), Crude, Gold, USD/INR
- Display as a compact table at the bottom
- Source: Yahoo Finance or a free API

---

## Milestone 5 — Automation & Reliability

> Goal: Fully automated, zero-touch daily emails.

### 5a. GitHub Actions — End-to-End Test
- Push branch, add repository secrets
- Trigger manually via `workflow_dispatch` to test
- Verify email arrives from CI environment

### 5b. Error Handling & Retries
- Add try/except around each pipeline step so one failure doesn't kill the whole run
- If TradingView screenshots fail, still send the email without them
- If Gemini fails, use fallback narrative (already implemented)

### 5c. Logging
- Add structured logging (timestamps, step durations)
- GitHub Actions logs are retained — useful for debugging

### 5d. NSE Market Holiday Handling
- Skip runs on NSE holidays (Republic Day, Holi, Diwali, etc.)
- Maintain a simple holiday list or check if market data is stale

---

## Milestone 6 — Future Ideas (Backlog)

These are nice-to-haves, not part of the initial build.

| Idea | Notes |
|---|---|
| **Options PCR Data** | Put-Call ratio, Max Pain — adds sophisticated sentiment signal |
| **Web Dashboard** | Render the same email as a web page (static site on GitHub Pages) |
| **Telegram Bot** | Send a shorter summary via Telegram as well |
| **Historical Archive** | Save each day's data + email HTML to a `data/` folder, build a browsable archive |
| **Multi-recipient** | Support a small mailing list (use BCC or a service like SendGrid) |
| **PDF Export** | Attach a PDF version of the report for offline reading |
| **Custom Watchlist** | Track a personal portfolio of stocks alongside the market report |

---

## How to Use This Roadmap

1. Work through milestones **in order** — each builds on the previous
2. Within each milestone, tackle steps **sequentially** — validate before moving on
3. After each milestone, **commit and test** the full pipeline end-to-end
4. If something breaks, fix it before adding new features
