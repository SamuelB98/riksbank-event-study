# Riksbank event study: project plan

Dec 5, 2026 · @Sam

## Overview

The project asks one question: **when the Riksbank announces a policy rate decision, how much do Swedish government bond yields, the krona and the OMXS30 move, and do they move more when the decision is a surprise?** It takes about 3 weeks, roughly 30 to 40 hours of work.

The end product is a small, tidy GitHub repo with:

- a data pipeline that downloads and cleans Riksbank and market data with one command
- a table of every policy decision since 2015 with its date, rate change and a surprise measure
- event-window returns for each market around each decision
- regressions of market moves on the surprise, with robust standard errors
- a short write-up (notebook plus README) with 3 to 4 charts and your interpretation

What you learn: pandas time series (dates, joins, business days), working with a public API, the event-study method from empirical finance, OLS with statsmodels and why robust standard errors matter, and writing tested Python in `src/` modules. It builds directly on the habits from Portfolio Risk Analyzer.

## Data sources

Everything you need is free. The Riksbank's SWEA API covers rates, yields and the krona; OMXS30 comes from Yahoo Finance (as in your last project) or Nasdaq; decision dates you build by hand from the Riksbank website.

| Data | Source | Series or ticker | Notes and limits |
| --- | --- | --- | --- |
| Policy rate | [SWEA API](https://www.riksbank.se/en-gb/statistics/interest-rates-and-exchange-rates/retrieving-interest-rates-and-exchange-rates-via-api/series-for-the-api/) | `SECBREPOEFF` | Daily from 1994. Shows the rate when it takes **effect** (about a week after the decision), so it cannot give you decision dates. |
| Government bond yields | SWEA API | `SEGVB2YC`, `SEGVB5YC`, `SEGVB10YC` | Daily, one value per day. Your main outcome variables. |
| Treasury bills (SSVX) | SWEA API | `SETB1MBENCHC`, `SETB3MBENCH`, `SETB6MBENCH` | Short rates for the surprise measure. |
| STIBOR | SWEA API | `SEDP1MSTIBORDELAYC`, `SEDP3MSTIBORDELAYC` | Fixed at 11:00, after a 09:30 announcement, so the decision-day change captures the news. Alternative surprise measure. |
| SEK exchange rates | SWEA API | `SEKEURPMI`, `SEKUSDPMI` (KIX: look it up in `/Series`) | Quoted as SEK per 1 unit of foreign currency. Check the units note on the FAQ: quoting changed in Nov 2023. |
| OMXS30 | Yahoo Finance via `yfinance` | `^OMX` | Free and easy, but unofficial and occasionally gappy. Fallback: the [Nasdaq index page](https://indexes.nasdaq.com/Index/Overview/OMXS30) has a history view with a download button. |
| Decision dates | [Riksbank decision pages](https://www.riksbank.se/en-gb/monetary-policy/monetary-policy-report/) | hand-built CSV | About 6 to 8 per year, roughly 70 events from 2015 to 2026. Latest: 4 Nov 2026, rate raised 0.25 pp to 2 per cent ([press release](https://www.riksbank.se/en-gb/press-and-published/notices-and-press-releases/press-releases/2026/policy-rate-raised-to-2-per-cent/)). |

**API basics.** Base URL `https://api.riksbank.se/swea/v1/`. Useful endpoints: `/Series` (list every series), `/Observations/{seriesId}/{from}/{to}` (one series over a date range), `/Observations/Latest/{seriesId}`. No key is needed, but without one you get **5 calls per minute and 1,000 per day** per IP address. A free key from the [API portal](https://developer.api.riksbank.se) raises that to 200 per minute ([FAQ](https://www.riksbank.se/en-gb/statistics/interest-rates-and-exchange-rates/retrieving-interest-rates-and-exchange-rates-via-api/faq--the-api-for-interest-rates-and-exchange-rates/)). Either way: download each series once, save it to `data/raw/`, and never hit the API again unless you want fresh data.

**Expectations data.** The Prospera survey of money-market participants' expected policy rate exists, but it is monthly or quarterly and not offered as a clean download, so it is a stretch goal, not a requirement. The market-based surprise (next section) is the standard approach anyway.

**Check before you build.** Series IDs occasionally change. Your very first task is to call `/Series` and confirm every ID above in the JSON it returns.

## Methods

The core idea: compare how much markets move on decision days with how much they move on ordinary days, then ask whether the size of the move depends on how surprising the decision was.

### 1. Event windows (daily data)

The Riksbank usually publishes at 09:30 Stockholm time, and your data has one value per day. So the event window is **close of day t−1 to close of day t**, where t is the decision day. Later you test a wider window, t−1 to t+1, to see whether the reaction keeps going or reverses.

- Yields: change in **basis points**, Δy = (y\_t − y\_{t−1}) × 100
- SEK and OMXS30: **log return in per cent**, r = 100 × ln(P\_t / P\_{t−1})
- Sign convention for SEK: with SEK per EUR, a fall means the krona **strengthened**. Write this down once in the README; it trips everyone up.

### 2. Do decision days look different?

Before any regression: compare the standard deviation of daily changes on decision days with all other days. If 2-year yields move about twice as much on decision days, that is already a finding. A simple test is a regression of |Δy| on a decision-day dummy.

### 3. The surprise measure

A rate hike that everyone expected should move markets very little. You need the **unexpected** part. Two options, both from the SWEA API:

- **Main:** the decision-day change in the 1-month treasury bill or 1-month STIBOR. Short rates price the expected policy rate, so their change on the day mostly reflects news. This is the daily-data version of Kuttner (2001), the classic paper here.
- **Simple benchmark:** the actual rate change (0, ±0.25, ±0.50 pp). Compare results: the surprise should explain markets much better than the raw change. That contrast is a nice result for your write-up.

### 4. Regressions

For each market m, across all decision days:

```latex
\Delta y^{m}_{t} = \alpha + \beta \, \text{Surprise}_{t} + \varepsilon_{t}
```

β tells you how many basis points the 2-year yield moves per 1 bp of surprise. Use `statsmodels` OLS with **heteroskedasticity-robust standard errors** (`cov_type="HC1"`): decision days in 2022 had much bigger moves than in 2015, so the error variance is not constant. Optional extensions, if you have time:

- run it for 2-, 5- and 10-year yields to see how the effect fades along the curve
- add a dummy for the negative-rate period (2015 to 2019) or the 2022 to 2023 hiking cycle
- separate hikes from cuts

### 5. Honest caveats for the write-up

- With about 70 events, estimates are noisy. Report confidence intervals, not just stars.
- Daily windows include other news from the same day (ECB, US data). Note it; intraday data would fix it but is not free.
- The decision also comes with a new rate-path forecast and a press conference. Your surprise mixes all of it.

## Repo structure

Same shape as Portfolio Risk Analyzer, so it will feel familiar. Suggested name: `riksbank-event-study`. You create every file yourself; build it up phase by phase rather than all at once.

```
riksbank-event-study/
├── README.md            question, data, how to run, findings
├── CLAUDE.md            instructions for Claude Code (see below)
├── requirements.txt     pandas, requests, yfinance, statsmodels, matplotlib, pytest
├── .gitignore           .venv/, __pycache__/, data/raw/
├── data/
│   ├── decisions.csv    hand-built: date, old_rate, new_rate, change_pp, notes
│   ├── raw/             untouched API downloads (not committed)
│   └── processed/       cleaned daily panel
├── src/
│   ├── fetch.py         download SWEA series and OMXS30, save to data/raw
│   ├── clean.py         align dates, build one daily table
│   ├── events.py        event-window changes, surprise measure
│   └── models.py        regressions, result tables
├── tests/
│   ├── test_clean.py
│   └── test_events.py
└── notebooks/
    ├── 01_explore.ipynb
    └── 02_results.ipynb
```

The rule that keeps it clean: **logic lives in `src/`, notebooks only call functions and show results.** If you copy the same code into two notebook cells, it belongs in `src/`.

## Milestones

Three weeks, about 30 to 40 hours in total. The core uses three markets (2-year yield, EUR/SEK, OMXS30) and decisions from 2015, about 70 events. Each week ends with something that runs and a commit.

1. **Week 1: setup, decision dates, data**
   - Learn: virtual environments, `requirements.txt`, git basics, APIs and JSON, `pd.read_csv` with `parse_dates`, joins, your first pytest test.
   - Do: create the repo and `.venv`; write a short script that calls `/Series` and confirms the series IDs; fill `decisions.csv` from the Riksbank decision pages, 2015 to today; write `fetch.py` (download each series once) and `clean.py` (one daily table with the 2-year yield, EUR/SEK, the 1-month rate and OMXS30).
   - Done when: one command rebuilds `data/processed/`, and tests check that every decision date is a weekday and there are no duplicate dates.
2. **Week 2: event windows and regressions**
   - Learn: `.shift()`, `.diff()`, log returns, the previous trading day, OLS in `statsmodels`, robust standard errors.
   - Do: `events.py` computes the t−1 to t change for each market and the surprise for each decision; `models.py` runs the regression per market and returns one table of β, robust SE and R².
   - Done when: a test with three made-up days gives the change you calculated by hand, and you can say in one sentence what β for the 2-year yield means.
3. **Week 3: write-up**
   - Learn: telling a result clearly, honest limits.
   - Do: `02_results.ipynb` with 3 to 4 charts (decision-day vs normal-day moves, surprise vs yield change scatter) and the results table; a README with question, data, method, findings, caveats.
   - Done when: a classmate could clone the repo and reproduce your results.

**Optional extras** if you have time afterwards: 5- and 10-year yields, decisions back to 2010, hikes vs cuts, and the stretch goals below.

## Using Claude Code as a tutor

The goal is that **you write the code and Claude explains, questions and reviews it**. If Claude writes whole functions for you, you finish faster but learn far less, and your exam-season self will not understand the repo.

### The loop for each function

1. **Ask for the concept, not the code.** "What does `.shift(1)` do on a daily series?"
2. **Write a first version yourself**, even if it is ugly. Read the pandas docs when stuck.
3. **Ask for a review** with the file attached (type `@src/events.py` in the chat).
4. **Fix it yourself** from the hints, then ask Claude to write a test idea you then code.
5. **Explain it back.** Tell Claude how the function works and ask it to correct you.

When Claude offers to edit a file, the VS Code extension shows the change as a diff you accept or reject. While learning, reject edits to `src/` and type the change yourself. Use plan mode (switch modes with Shift+Tab in the chat box) when you want a plan with no edits at all.

### Example prompts

- "Explain what this API response JSON contains, field by field. Don't write code." (paste the output)
- "I want a function that returns the change from the previous trading day to the decision day. Give me hints and the pandas methods I need, not the solution."
- "Review `@src/events.py` like a strict teacher. List bugs and unclear names, but don't fix them."
- "This error appeared: \[paste traceback\]. Explain what it means and where to look. Don't fix it."
- "Quiz me with 3 questions about what HC1 robust standard errors do and why I need them here."
- "Read my regression output and ask me what I think β means before you tell me."
- "I'm about to commit. What should my commit message say, and is anything in the diff I shouldn't commit?"

### A CLAUDE.md to start with

Create this file at the repo root. Claude Code reads it automatically every session, so you don't have to repeat yourself.

```markdown
# Riksbank event study

Learning project: how Swedish bond yields, SEK and OMXS30 react to
Riksbank policy decisions. I'm learning Python, pandas and VS Code.

## How to help me
- Act as a tutor. Explain concepts and give hints before solutions.
- Do not edit files in src/ or tests/ unless I explicitly ask.
  Show code in chat instead, short and commented.
- When reviewing, list problems and ask me questions; let me fix them.
- Explain at beginner level and define jargon the first time.
- Ask before installing packages, downloading data or running git commands.

## Project conventions
- Logic in src/, notebooks only call functions.
- Yields in per cent; changes in basis points. Returns as 100 * log ratio.
- SEK rates are SEK per 1 unit of foreign currency (down = stronger krona).
- Event window: close t-1 to close t; t = decision day (announced 09:30).
- Data: data/raw is untouched downloads, never edited by hand.
- Tests with pytest; run with `pytest -q`.
```

Update it as you go: whenever you find yourself explaining the same thing to Claude twice, add a line.

## Pitfalls and stretch goals

**Common traps**

- **Effective date vs decision date.** The rate in `SECBREPOEFF` changes about a week after the decision. Always use the announcement date from `decisions.csv`.
- **Holidays and missing days.** Swedish holidays differ from US ones. "t−1" must mean the previous day with data, not the previous calendar day.
- **Units.** Yields in per cent, changes in basis points. Mixing them gives a β that is off by 100.
- **Look-ahead.** The surprise must use only data from t−1 and t, never later days.
- **Rate limits.** Five calls a minute without a key. Cache downloads in `data/raw/` and add `time.sleep(13)` between calls in `fetch.py`.
- **Yahoo gaps.** Check `^OMX` for missing days around your event dates before trusting it.

**Stretch goals, once the core works**

- Hand-collect analyst expectations for the last 20 to 30 decisions from news reports and compare with the market-based surprise.
- Split the surprise into a "rate" part and a "forward guidance" part using the 1-month and 2-year moves (in the spirit of Gürkaynak, Sack and Swanson, 2005).
- Compare with ECB decision days: does the krona react to Frankfurt as much as to Stockholm?
- Turn it into a short seminar paper for a master's course.

## Sources

- [Riksbank: series for the API](https://www.riksbank.se/en-gb/statistics/interest-rates-and-exchange-rates/retrieving-interest-rates-and-exchange-rates-via-api/series-for-the-api/)
- [Riksbank: API FAQ, rate limits and endpoints](https://www.riksbank.se/en-gb/statistics/interest-rates-and-exchange-rates/retrieving-interest-rates-and-exchange-rates-via-api/faq--the-api-for-interest-rates-and-exchange-rates/)
- [Riksbank: monetary policy decisions by year](https://www.riksbank.se/en-gb/monetary-policy/monetary-policy-report/)
- [Riksbank: policy rate raised to 2 per cent, 4 Nov 2026](https://www.riksbank.se/en-gb/press-and-published/notices-and-press-releases/press-releases/2026/policy-rate-raised-to-2-per-cent/)
- [Nasdaq: OMX Stockholm 30 index page](https://indexes.nasdaq.com/Index/Overview/OMXS30)
