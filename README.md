# DailyBriefing

Automated daily Indian market briefing pipeline. It pulls NSE market data, captures supporting charts, generates a short narrative, renders an HTML email, and can send it through Gmail SMTP.

## What It Does

- Fetches major index, sector, breadth, VIX, and Nifty 50 mover data from NSE via `jugaad_data`
- Captures TradingView charts and heatmaps with Playwright
- Builds Plotly bar charts for index and sector performance
- Generates a short opening summary with Gemini, with a local fallback when no API key is set
- Produces a dark-themed HTML email with inline images
- Sends the email manually or on a weekday GitHub Actions schedule

## Project Files

- `main.py`: full production pipeline, including email send
- `test_pipeline.py`: local pipeline run that writes `test_output.html` instead of sending mail
- `market_data.py`: NSE data fetch and shaping
- `chart_gen.py`: TradingView screenshots and Plotly chart generation
- `narrative.py`: Gemini prompt and fallback summary
- `email_builder.py`: HTML/plain-text email rendering
- `email_sender.py`: Gmail SMTP delivery
- `.github/workflows/daily_briefing.yml`: scheduled CI run

## Requirements

- Python 3.10+
- Chromium installed through Playwright
- Gmail App Password for SMTP sending
- Optional Gemini API key for AI-generated narrative

## Local Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
playwright install chromium
```

3. Create your environment file:

```bash
cp .env.example .env
```

4. Populate these variables in `.env`:

- `GMAIL_USER`
- `GMAIL_APP_PASS`
- `RECIPIENT_EMAIL`
- `GEMINI_API_KEY` (optional)

## Running

Generate a local preview without sending email:

```bash
python test_pipeline.py
```

Run the full pipeline and send the email:

```bash
python main.py
```

## Notes

- If `GEMINI_API_KEY` is missing, the project uses a rule-based fallback summary.
- TradingView capture is the most brittle part of the pipeline because it depends on page structure and page load timing.
- `pyproject.toml` and `requirements.txt` are aligned so either dependency path reflects the same runtime needs.

## GitHub Actions

The scheduled workflow runs on weekdays at `10:35 UTC`, which corresponds to `4:05 PM IST`, and expects these repository secrets:

- `GMAIL_USER`
- `GMAIL_APP_PASS`
- `RECIPIENT_EMAIL`
- `GEMINI_API_KEY`
