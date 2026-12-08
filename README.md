# riksbank-event-study
Event study: how Swedish bond yields, SEK and OMXS30 react to Riksbank policy decisions


## Data

All rate and FX series come from the Riksbank SWEA API
(series IDs checked with `src/check_series.py`).

### Data notes
- 1-month STIBOR (`SEDP1MSTIBORDELAYC`) ends on 2020-07-03 in SWEA, so it is used only as a cross-check for 2015-2020. See "Surprise measure" below.
- KIX (krona index, trade-weighted):
  `SEKKIX92`, base 1992-11-18 = 100. Higher = weaker krona.


## Surprise measure

The surprise is the change in the 3-month Swedish treasury bill rate (SWEA series `SETB3MBENCH`) from the previous day with data (t-1) to the decision day (t) in basis points. Short-term market rates reflect what investors expect the policy rate to be over the next few months. An expected decision is already reflected in the rate the day before, so only the unexpected part of the decision moves the rate on the decision day(the daily-data version of Kuttner, 2001).

**Candidates compared.** Three short rates were compared against the 2-year government bond yield on decision days 2015-2016:

- **1-month T-bill (`SETB1MBENCHC`), not used.** It shows large moves that the other rates do not. On 2016-02-11 it fell 57.1 bp while the 2-year yield fell 4.1 bp, and reversed the next day. On 2015-02-12 it rose 10.8 bp while the 2-year yield fell 13.1 bp. Noise in the surprise measure would bias the estimated effect towards zero.
- **1-month STIBOR (`SEDP1MSTIBORDELAYC`), cross-check only.** It moves in the same direction as the 2-year yield on the days mentioned above, but the series ends on 2020-07-03, so it covers only 34 of the 74 decisions.
- **3-month T-bill (`SETB3MBENCH`), main measure.** It moves in line with the 2-year yield and STIBOR and covers 72 of 74 decisions.

**Missing values.** There is no 3-month T-bill observation on 2018-10-24 and 2021-04-27. These two decisions are dropped from the regression rather than filled in, because filling would mean inventing values that were never observed. Both were no-change decisions with very small market moves.

**Caveat.** A 3-month rate reflects expectations over roughly the next two policy meetings, so the measure captures news about the near-term rate path and not only about the decision itself.