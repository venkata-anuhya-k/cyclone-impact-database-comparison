# Cyclone impact database comparison: EM-DAT vs Wikimpacts 1.0 (India, 2020–2021)

A small, reproducible check of how two global disaster impact databases
record the same events. It compares the tropical cyclones that affected
India in 2020–2021 in **EM-DAT** and **Wikimpacts 1.0** and asks three
questions:

1. **Coverage:** is each cyclone recorded in both databases?
2. **Agreement:** where both record it, how close are the reported
   deaths and economic damage?
3. **Location quality:** are the affected areas plausible?

## Main findings

| | |
|---|---|
| Cyclones in either database | 9 |
| Recorded in both | 6 (Amphan, Jawad, Nisarga, Nivar, Tauktae, Yaas) |
| Only in EM-DAT | Gulab, Shaheen |
| Only in Wikimpacts | Burevi |
| Damage within 20% | 3 of 6 (Nisarga, Tauktae, Yaas) |
| Damage differs substantially | Amphan (1.95×), Nivar (6.6×) |
| No damage figure in one database | Jawad |
| Wikimpacts entries listing *San Francisco, California* among affected areas | 6 of 7 |

Notes on interpretation:

- **Amphan:** Wikimpacts lists Bangladesh among the affected countries,
  while the EM-DAT record used here is the India entry, so part of the
  difference reflects a different spatial scope rather than an error.
- **Nivar:** the 6.6× difference has no obvious scope explanation and
  is the clearest case where the two databases disagree.
- **San Francisco:** the same set of unrelated locations (San Francisco,
  Lapthal post, Kaurik) appears in most Indian cyclone entries, which
  points to a systematic geocoding artefact in the automated extraction.
- Deaths agree exactly for 3 of 6 shared events and differ for the
  others (e.g. Tauktae 198 vs 348).

This is a deliberately small comparison. It illustrates the kinds of
differences that matter when impact databases are combined; it is not
a statistical evaluation of either database.

## Method

- **EM-DAT:** custom export, country India, disaster subtype
  *Tropical cyclone*, start year 2020–2021. Damage uses
  *Total Damage, Adjusted ('000 US$)*.
- **Wikimpacts 1.0:** event-level records for tropical cyclones
  affecting India, filtered to 2020–2021 and excluding season-summary
  entries. Damage uses `Total_Damage_Min` (inflation-adjusted USD).
- Events are matched on the normalised storm name.
- Damage agreement is classified from the ratio Wikimpacts / EM-DAT:
  within 20% = agree; 20–50% = moderate difference;
  factor of 1.5 or more = substantial difference.

Both databases adjust damage for inflation, but to slightly different
reference years, so small differences (a few percent) are expected.

## Reproduce

The raw data are **not included** because of their licence terms.

1. **EM-DAT:** register at <https://public.emdat.be>, create a custom
   request for India, natural disasters, 2020–2021, and save the
   export as `data/raw/emdat_export.xlsx`.
2. **Wikimpacts 1.0:** download the tropical cyclone records for India
   from the Wikimpacts website or repository
   (<https://github.com/VUB-HYDR/Wikimpacts>) and save them as
   `data/raw/wikimpacts_india_tc.csv`.
3. Run:

```bash
pip install -r requirements.txt
python src/compare.py --emdat data/raw/emdat_export.xlsx \
                      --wikimpacts data/raw/wikimpacts_india_tc.csv \
                      --out results/
```

Outputs: `results/comparison_table.csv` and `results/summary.txt`.

## Data sources

- EM-DAT, CRED / UCLouvain, Brussels, Belgium – www.emdat.be
- Li, N. et al. (2026). Wikimpacts 1.0: a new global climate impact
  database based on automated information extraction from Wikipedia.
  *Natural Hazards and Earth System Sciences*, 26, 2609.

## Author

Venkata Anuhya Kavalakuntla – [github.com/venkata-anuhya-k](https://github.com/venkata-anuhya-k)

## Licence

Code: MIT (see `LICENSE`). Data remain subject to the terms of their
original providers.
