# Riksbank event study
How do Swedish government bond yields, the krona and OMXS30 react to
Riksbank policy rate decisions? 

Using 72 decisions from 2015 to 2026,
a 10 bp hawkish surprise raises the 2-year yield by about 3 bp and
lowers OMXS30 by about 0.3%. The effect on the krona is too small to
tell apart from zero.

## How to run

Run all commands from the project root folder, in this order.

**1. Set up the environment** (once)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On Mac/Linux, activate with `source .venv/bin/activate` instead.

**2. Download the raw data** (once; it takes about 3 minutes because of the API rate limit)

```powershell
python src/fetch.py
```

**3. Build the data and run the regressions**

```powershell
python src/clean.py
python src/events.py
python src/models.py
```

`clean.py` builds `data/processed/daily.csv`, `events.py` builds `data/processed/events.csv`, and `models.py` prints the results table.

**4. Run the tests**

```powershell
pytest -q
```

**5. Recreate the tables and figures**

Open `notebooks/02_results.ipynb` in VS Code, select the `.venv` interpreter as the kernel (top right), and click **Run All**. The charts are saved to `figures/`.

## Data

| Variable | Column | Source | Series / ticker |
| --- | --- | --- | --- |
| 2-year government bond yield, % | `gov_2y` | Riksbank SWEA API | `SEGVB2YC` |
| EUR/SEK, SEK per 1 EUR | `eursek` | Riksbank SWEA API | `SEKEURPMI` |
| 3-month treasury bill rate, % (surprise measure) | `tbill_3m` | Riksbank SWEA API | `SETB3MBENCH` |
| 1-month treasury bill rate, % (compared, not used) | `tbill_1m` | Riksbank SWEA API | `SETB1MBENCHC` |
| 1-month STIBOR, % (compared) | `stibor_1m` | Riksbank SWEA API | `SEDP1MSTIBORDELAYC` |
| OMXS30 index, daily close | `omxs30` | Yahoo Finance via `yfinance` | `^OMX` |

**Sources.** Rates and exchange rates come from the Riksbank's
[SWEA API](https://www.riksbank.se/en-gb/statistics/interest-rates-and-exchange-rates/retrieving-interest-rates-and-exchange-rates-via-api/)
(no API key needed). OMXS30 comes from
[Yahoo Finance](https://finance.yahoo.com/quote/%5EOMX/) via the
`yfinance` Python package.

Data is downloaded from 2014-01-01. The sample ends on 2026-12-04
(`SAMPLE_END` in `src/clean.py`). SWEA series IDs were checked with
`src/check_series.py`. `src/fetch.py` also downloads a few series that
are not used yet (5- and 10-year yields, 6-month T-bill, 3-month STIBOR,
USD/SEK, KIX), for possible extensions.

**Decision dates.** `data/decisions.csv` is built by hand from the Riksbank's [monetary policy decisions](https://www.riksbank.se/en-gb/monetary-policy/monetary-policy-report/). It has one row per monetary policy decision with the columns `date`, `old_rate`, `new_rate`, `change_pp`, `notes` and `source_url` (a link to the press release). It covers 74 decisions from 2015-02-12 to 2026-11-04.

**Raw data.** `data/raw/` holds the untouched downloads and is never
edited by hand. It is not in git: run `python src/fetch.py` to
recreate it.

### Data notes
- 1-month STIBOR (`SEDP1MSTIBORDELAYC`) ends on 2020-07-03 in SWEA, so
  it was used only to compare surprise measures. See "Surprise measure"
  below.
- KIX (krona index, trade-weighted): `SEKKIX92`, base 1992-11-18 = 100.
  Higher = weaker krona.

## Units and conventions

- **Event window.** From the previous day with data (t−1) to the
  decision day (t). Decisions are announced at 09:30 Stockholm time,
  so the change on day t contains the market reaction. "Previous day
  with data" matters around holidays: missing days are skipped, not
  treated as zero change.
- **Rates.** Yields and short rates are in per cent. Changes are in
  basis points (1 bp = 0.01 percentage points), so a move from 2.10%
  to 2.05% is −5 bp.
- **Prices.** EUR/SEK and OMXS30 changes are log returns in per cent:
  100 × ln(P_t / P_{t−1}).
- **EUR/SEK sign.** EUR/SEK is the number of kronor per 1 euro, so a
  **rise means a weaker krona** and a fall means a stronger krona.
- **Surprise sign.** A positive surprise means short rates rose more
  than expected (a hawkish surprise); a negative surprise means they
  fell (a dovish surprise).

**Reading the regression coefficients (β):**

| Market | Unit of β | Expected sign |
| --- | --- | --- |
| 2-year yield | bp per 1 bp of surprise | positive |
| EUR/SEK | % per 1 bp of surprise | negative (krona strengthens) |
| OMXS30 | % per 1 bp of surprise | negative |


## Surprise measure

The surprise is the change in the 3-month Swedish treasury bill rate (SWEA series `SETB3MBENCH`) from the previous day with data (t-1) to the decision day (t) in basis points. Short-term market rates reflect what investors expect the policy rate to be over the next few months. An expected decision is already reflected in the rate the day before, so only the unexpected part of the decision moves the rate on the decision day.

**Candidates compared.** Three short rates were compared against the 2-year government bond yield on decision days 2015-2016:

- **1-month T-bill (`SETB1MBENCHC`), not used.** It shows large moves that the other rates do not. On 2016-02-11 it fell 57.1 bp while the 2-year yield fell 4.1 bp, and reversed the next day. On 2015-02-12 it rose 10.8 bp while the 2-year yield fell 13.1 bp. Noise in the surprise measure would bias the estimated effect towards zero.
- **1-month STIBOR (`SEDP1MSTIBORDELAYC`), compared, not used.** It moves in the same direction as the 2-year yield on the days mentioned above, but the series ends on 2020-07-03, so it covers only 34 of the 74 decisions.
- **3-month T-bill (`SETB3MBENCH`), main measure.** It mostly moves in line with the 2-year yield and STIBOR (see "One-day spikes" below) and covers 72 of 74 decisions.

**Missing values.** There is no 3-month T-bill observation on 2018-10-24 and 2021-04-27. These two decisions are dropped from the regression rather than filled in, because filling would mean inventing values that were never observed. Both were no-change decisions with very small market moves.

**One-day spikes.** On two no-change decisions, 2024-02-01 and 2024-03-27, the 3-month T-bill rate jumps by 17 and 20 bp and returns to its previous level the next day (for example 3.993 -> 4.159 -> 4.007). 
On both days the 2-year yield fell and the krona weakened, so the other markets read the decisions as dovish, not hawkish. These look like data artifacts rather than policy surprises. They are kept in the main regressions and excluded in a robustness check (`SPIKE_DATES` in `src/models.py`). It has not yet been checked whether other decision days show the same pattern.


## Findings

**1. Markets move more on decision days, especially bond yields.**
The standard deviation of daily changes on decision days, relative to
all other days, is 1.44 for the 2-year yield, 1.10 for EUR/SEK and
1.04 for OMXS30. The 2-year yield clearly reacts to Riksbank
decisions; for the krona and the stock market the difference is small.

![Decision-day volatility](figures/decision_day_volatility.png)

**2. Surprises move the 2-year yield in the expected direction.**
For each market, the decision-day move is regressed on the surprise:
Δy_t = α + β · surprise_t + ε_t, estimated by OLS over all decision
days with heteroskedasticity-robust (HC1) standard errors. 95%
confidence intervals in brackets:

| Market | β, all decisions (n = 72) | β, without spike days (n = 70) |
| --- | --- | --- |
| 2-year yield (bp per bp) | 0.30 [0.09, 0.52] | 0.44 [0.31, 0.58] |
| EUR/SEK (% per bp) | −0.010 [−0.036, 0.015] | −0.023 [−0.049, 0.002] |
| OMXS30 (% per bp) | −0.026 [−0.048, −0.004] | −0.033 [−0.062, −0.004] |

A 10 bp hawkish surprise raises the 2-year yield by about 3 bp on
average (R² = 0.11). Without the two spike days (see "One-day spikes")
the effect is larger and more precise: about 4.4 bp (R² = 0.19).

![Surprise vs 2-year yield](figures/scatter_surprise_gov2y.png)

**3. Stocks fall after hawkish surprises; the krona result is weak.**
A 10 bp hawkish surprise lowers OMXS30 by about 0.3%, and the
confidence interval excludes zero in both samples. EUR/SEK has the
expected negative sign (a stronger krona after a hawkish surprise),
but the interval includes zero, so the krona effect cannot be
distinguished from no effect.

![Coefficients with 95% confidence intervals](figures/beta_confidence_intervals.png)

## Limitations and open questions

- **Small sample.** With 72 decisions, the estimates are noisy. The
  confidence intervals in Findings are wide, and a few unusual days
  can change the results noticeably (see the spike days).
- **Other news on the same day.** The event window is a full trading
  day, so the moves also include other news from that day, such as
  ECB decisions or US data releases. This adds noise and is one reason
  the R² values are low. Intraday data would allow a narrower window,
  but it is not freely available.
- **What the surprise measures.** A Riksbank decision comes with a new
  rate-path forecast, a monetary policy report and a press conference.
  The surprise mixes all of these, and since the 3-month rate covers
  roughly the next two meetings, it reflects news about the near-term
  rate path, not only the decision itself.
- **Spike days were spotted in the scatter plot.** The two spike days
  were found by looking at the data, not by a rule set in advance.
  The main results therefore keep them, and dropping them is shown
  only as a robustness check.
- **Data quality.** The 3-month T-bill series has two missing decision days and at least two one-day spikes. OMXS30 comes from Yahoo
  Finance, which is unofficial and can have gaps.

### Open questions

- Do other decision days show the same spike-and-reverse pattern in
  the 3-month T-bill? Applying a fixed rule to all 72 decisions (a
  large 3-month move on day t that reverses on day t+1) would show it.
- On some decisions with almost no 3-month surprise, the 2-year yield
  moved a lot (for example 2015-03-18, 2015-12-15 and 2016-04-21). Is
  this stale 3-month data, or news about the longer rate path that a
  3-month rate cannot capture?
- Do the results hold with 1-month STIBOR as the surprise measure for
  2015–2020?

## Use of AI

I used Claude (Anthropic) as a tutor in this project: to explain
concepts, suggest code in small steps and review my work. I typed in
and ran the code myself, and I am responsible for any errors.