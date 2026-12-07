# riksbank-event-study
Event study: how Swedish bond yields, SEK and OMXS30 react to Riksbank policy decisions


## Data

All rate and FX series come from the Riksbank SWEA API
(series IDs checked with `src/check_series.py`).

### Data notes
- STIBOR series (`SEDP1MSTIBORDELAYC`, `SEDP3MSTIBORDELAYC`) are closed in SWEA since 2020-07-03. THe main suprise measure therefore uses the 1-month T-bill (`SETB1MBENCHC`); STIBOR is used only as a robustness check for 2015-2020.
- KIX (krona index, trade-weighted):
  `SEKKIX92`, base 1992-11-18 = 100. Higher = weaker krona.
