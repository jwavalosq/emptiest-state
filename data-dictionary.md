# Data dictionary: emptiest state dataset package

Plain words first. This package turns three public Census downloads into
clean tables that Power BI and R can both read. One command rebuilds
everything: `python3 pipeline/build_dataset.py`.

## Layers

- `data/raw/` original Census downloads, untouched. Population estimates
  `co-est2024-alldata.csv` (Vintage 2024, July 1, 2024), Gazetteer county
  and state land area zips (2024), boundary shapefiles in `data/raw/geo/`
  (gitignored, re-downloaded by scripts/build_maps.py). URLs, vintage, and
  download date (December 23, 2026) are in PROVENANCE.md. The pipeline
  re-downloads a missing raw file from Census automatically.
- `data/staging/` cleaned tables, typed columns, trimmed names.
- `data/modeled/` star schema CSVs for Power BI and R. CSV is the shared
  format on purpose: both tools read it with no drivers and no admin
  rights. Parquet was skipped because the build environment has no
  Parquet library and the largest modeled table is about 225 KB, so CSV
  loses nothing here.
- `data/processed/` the original story-site tables, unchanged.

## Staging tables

### stg_county_population.csv, 3,144 rows, one row per county equivalent
- `county_geoid` text, 5-digit Census county code, key. Zero-padded, keep as text.
- `state_name` text, trimmed.
- `county_name` text, trimmed. Includes boroughs, census areas, independent cities, Connecticut planning regions.
- `population_2024` integer, July 1, 2024 estimate. An estimate, not a headcount.

Rules: only county-equivalent rows (SUMLEV 50) are kept. No imputation.
Duplicate keys fail the pipeline.

### stg_county_land.csv, 3,222 rows, one row per Gazetteer county row
- `county_geoid` text, 5-digit key.
- `state_abbr` text, postal abbreviation.
- `land_sq_mi` number, land area in square miles, water excluded.
- `water_sq_mi` number, carried for transparency, never used in density.
- `latitude`, `longitude` numbers, internal point, for reference only.

Note: 3,222 rows because the Gazetteer also lists 78 Puerto Rico
municipios. They drop out at the modeled join because the estimates file
has no population for them. That drop is stated, never silent.

### stg_state_land.csv, 52 rows, cross-check only
- `state_geoid` text, 2-digit key. `state_abbr` text.
- `state_land_sq_mi_gazetteer` number, official state land area.
  Modeled state land is the sum of county land and matches this file.

## Modeled tables, the star schema

### dim_state.csv, 51 rows, one row per state plus DC
- `state_geoid` text, 2-digit key. `state_name`, `state_abbr` text.
- `in_contest_50_states` true or false. False only for District of
  Columbia, kept as a labeled contrast, never ranked. Filter to true for
  every contest visual.
- `is_candidate` true for the seven candidates: Alaska, Wyoming, Montana,
  North Dakota, South Dakota, New Mexico, Nevada.
- `county_equivalents` integer count. `population_2024` integer.
  `land_sq_mi` number, sum of county land.
- `largest_county_name` text. `largest_county_pop_share_pct` number,
  percent of state population in that county (Anchorage 39.128, Clark 73.417).

### dim_county.csv, 3,144 rows, one row per county equivalent
- `county_geoid` text key, `state_geoid` text foreign key to dim_state.
- `state_name`, `state_abbr`, `county_name` text.
- `land_sq_mi`, `water_sq_mi` numbers. `latitude`, `longitude` numbers.

### dim_round.csv, 4 rows, one row per contest round
- `round_number` integer 1 to 4. `round_name` text.
- `metric_name`, `metric_unit`, `winner_rule`, `definition` text.
  Rounds 1 to 3 lowest wins. Round 4 highest wins.

### fact_county_population.csv, 3,144 rows, one row per county equivalent
- `county_geoid`, `state_geoid` text keys.
- `population_2024` integer. `land_sq_mi` number.
- `density_per_sq_mi` number, population divided by land.
- `is_empty_under_1_per_sq_mi` true or false. 70 counties are true.

### fact_state_rounds.csv, 200 rows, one row per state per round
- `state_geoid` text key, `state_name` text, `round_number` integer key.
- `metric_value` number, the round metric. Units by round: rounds 1 and 2
  people per sq mi, rounds 3 and 4 percent of state land.
- `support_count` integer or blank. Round 3: counties needed to reach
  90 percent of people. Round 4: empty county count. Blank in rounds 1 and 2.
- `support_value` number or blank. Round 3: exact population percent in
  those counties. Round 4: empty land in sq mi. Blank in rounds 1 and 2.
- `rank_in_round` integer 1 to 50, rank 1 is emptiest under that round.
- `is_winner` true for the four round winners only.

## Relationships for Power BI

- dim_state[state_geoid] one to many fact_state_rounds[state_geoid]
- dim_round[round_number] one to many fact_state_rounds[round_number]
- dim_state[state_geoid] one to many dim_county[state_geoid]
- dim_county[county_geoid] one to one fact_county_population[county_geoid]

## Caveats, state them in every report

- Population figures are July 1, 2024 estimates, not a headcount. A newer
  vintage will move small decimals. Winners have wide margins.
- County geography is coarse, above all in Alaska. Lived density is honest
  at county level, not street level.
- Land area only, water excluded everywhere.
- Round 3 adds whole counties, so the winning share can hold slightly
  more than 90 percent of people. Nevada holds 90.722 percent.
- National maps use Alaska and Hawaii insets with Alaska scaled down.
  That is display only, it never changes a number.
