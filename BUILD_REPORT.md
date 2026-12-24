# Build Report

## What was built

A four-round data contest answering one question: which is the emptiest state in America? Seven candidates, Alaska, Wyoming, Montana, North Dakota, South Dakota, New Mexico, and Nevada, ranked against all 50 states in every round.

## Headline results, verified by script

- Round 1 raw density: Alaska 1.296 people per square mile, Wyoming 6.052, Montana 7.813. Densest state New Jersey 1,291.762. District of Columbia contrast 11,488.565, not ranked.
- Round 2 lived density: Wyoming 12.932, Montana 30.714, North Dakota 49.296, Alaska 69.804, Nevada 244.662.
- Round 3 concentration: Nevada 13.064 percent of land holds 90.722 percent of people in 3 counties. Utah 19.163 percent, Alaska 20.815 percent. Wyoming 72.374 percent, rank 46.
- Round 4 empty land: Alaska 85.930 percent, 490,869 square miles, 17 of 30 county equivalents. Nevada 24.829 percent, Montana 18.574 percent. Only 12 states have any county under 1 person per square mile. 70 county equivalents nationally sit under that line.
- Emptiest county equivalent: Yukon-Koyukuk Census Area, Alaska, 5,099 people, 145,769 square miles, 0.035 people per square mile.
- Alaska land, 571,242 square miles, exceeds Texas plus California plus Montana combined, 562,668 square miles.
- Clark County holds 73.417 percent of Nevada. Anchorage Municipality holds 39.128 percent of Alaska.

## Deliverables

- 6 notebooks in `notebooks/`, executed end to end, 0 errors. Chapter 6 is the maps.
- 8 charts and 9 maps in `charts/`, duplicated in `docs/charts/` for the story site, plus 7 candidate state silhouettes in `docs/maps/`.
- Maps added December 23, 2026 at Jesus's request: one choropleth per round for all 50 states (09 to 12), national county density map with all 3,144 county equivalents (13), Alaska, Nevada, and Wyoming county close-ups (14 to 16), and a three winners map (17). Same verified numbers, no finding changed. National maps use Albers equal area with Alaska and Hawaii insets, Alaska scaled down and labeled. Density maps use log scale, stated on each legend. Round 4 uses teal intensity for empty land share with gray for the 38 states at zero.
- Story site `docs/index.html`, contest rounds, candidate cards, ranking tables, final verdict.
- Processed tables: `data/processed/counties_2024.csv` with 3,144 county equivalents, `data/processed/state_metrics_2024.csv` with 50 ranked states plus the District of Columbia contrast row.
- 10 results tables in `results/`.
- Narration scripts `script-es.md` and `script-en.md`, plus `thumbnail-concept.md`. Scripts use only numbers verified in this build.
- `scripts/build_project.py`, `scripts/verify_headlines.py`, `scripts/run_all.sh`, `requirements.txt`.

## Verification

- `scripts/verify_headlines.py` re-reads the processed tables and asserts every headline number, winner, and rank quoted in the README, story site, and scripts. All checks pass.
- Notebooks were executed with nbconvert after the final data build. Zero error outputs.
- Em-dash character count is zero across README, story site, scripts, notebooks, and reports. Checked by script before publishing.

## Known limits

- County geography is coarse, above all in Alaska. A tract-level lived density would differ.
- Round 3 uses whole counties. A fractional-county version was tested during exploration and did not change any round winner.
- Vintage 2024 estimates will be superseded. Margins are wide enough that the story should survive a vintage update, but the exact decimals will move.

## Dataset package added December 24, 2026

Pilot for the Power BI and R replication plan. Same verified Census
numbers, no finding or winner changed.

- Pipeline: `pipeline/build_dataset.py`, one command, raw to staging to
  modeled, re-downloads missing raw Census files, 17 data quality checks
  pass, fails loudly on any break. Added to `scripts/run_all.sh`.
- Staging: stg_county_population 3,144 rows, stg_county_land 3,222 rows
  (78 Puerto Rico municipios drop at the modeled join, stated in the
  dictionary), stg_state_land 52 rows cross-check.
- Modeled star schema CSVs: dim_state 51 rows (DC flagged contrast),
  dim_county 3,144, dim_round 4, fact_county_population 3,144,
  fact_state_rounds 200 with rank and winner flag. CSV only, no Parquet:
  no Parquet library in the build environment and the largest table is
  about 225 KB.
- `checks.md` true numbers for Python, Power BI, and R.
  `data-dictionary.md` tables, columns, relationships, caveats.
- `powerbi/` Claude harness: instructions, five-page design brief with
  exact KPI values, ordered prompts with Step 0 checks. Dashboard .pbip
  not built yet, it happens on the work computer. Phase 1 maps are
  prebuilt images, Deneb or Shape Map is Phase 2.
- `r/README-r.md` R Markdown contract, report after Power BI.
- Headline verification still 24 of 24. Em-dash count zero in new and
  edited files.
