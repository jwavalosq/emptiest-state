# Provenance

Every number in this project comes from the three public Census files below. Map shapes come from the two Census boundary files in item 4. Shapes carry no numbers, they only draw the borders. Nothing was invented, estimated by me, or copied from a secondary ranking.

## Sources

1. **County population estimates**
   - U.S. Census Bureau, Population Estimates Program, Vintage 2024.
   - File: `co-est2024-alldata.csv`, county totals file, column `POPESTIMATE2024`, the July 1, 2024 population estimate.
   - URL: https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv
   - Local copy: `data/raw/co-est2024-alldata.csv`, 1,769,182 bytes as downloaded.
   - Note: these are official estimates, not a census headcount. The file covers the 50 states plus the District of Columbia. It does not cover Puerto Rico.

2. **County land area**
   - U.S. Census Bureau, 2024 Gazetteer, counties national file.
   - File: `2024_Gaz_counties_national.zip`, field `ALAND_SQMI`, land area in square miles.
   - URL: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_counties_national.zip
   - Local copy: `data/raw/2024_Gaz_counties_national.zip`. The file also lists Puerto Rico municipios, which are dropped at the merge because the estimates file has no matching population rows.

3. **State land area, cross-check**
   - U.S. Census Bureau, 2024 Gazetteer, state national file.
   - File: `2024_Gaz_state_national.zip`, field `ALAND_SQMI`.
   - URL: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_state_national.zip
   - Local copy: `data/raw/2024_Gaz_state_national.zip`. State land in the metrics table is the sum of county land, and it matches this state file.

4. **Map geometry, state and county boundaries**
   - U.S. Census Bureau, 2024 cartographic boundary files, 1:20,000,000 generalized resolution, made for display maps.
   - Files: `cb_2024_us_state_20m.zip` and `cb_2024_us_county_20m.zip`.
   - URLs: https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_state_20m.zip and https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_20m.zip
   - Local copies live in `data/raw/geo/`, kept out of git. `scripts/build_maps.py` downloads them again on a fresh clone.
   - Joins: states by postal abbreviation, counties by 5-digit GEOID against the processed county table. District of Columbia and Puerto Rico shapes are not drawn, the contest is the 50 states.

## Access date

Population and land files downloaded December 23, 2026, America/New_York. Boundary files downloaded December 23, 2026, America/New_York, for the maps update the same night.

## Scope decisions

- Contest scope is the 50 states. The District of Columbia is kept in the processed tables with `in_contest_50_states` set to false and no ranks, and it appears in the story only as a labeled contrast.
- Puerto Rico is excluded. Reason: it is not a state, and the county population estimates file does not cover it. Excluding it silently would be wrong, so the reason is stated here, in the README, and on the story site.
- County equivalents include Alaska boroughs and census areas, independent cities, and Connecticut planning regions, exactly as the Census files define them. 3,144 county equivalents matched between the two files, with zero unmatched population rows.
- Land area only. Water area is carried in the county table for transparency and never used in a density.

## Method definitions

- Raw density: state population estimate divided by state land square miles.
- Lived density: sum over counties of county population times county density, divided by state population. This is population-weighted density.
- Concentration: counties sorted by density descending, added whole until cumulative population first reaches at least 90 percent of the state total. Reported value is the land share of those counties, plus the exact population share they hold.
- Empty land: counties with density strictly under 1.0 person per square mile. Reported value is their combined land share of the state.
- Ranks run 1 to 50 among the states, with rank 1 meaning emptiest under that round definition. Ties share the best rank.

## Format inspiration

The contest structure, one question re-ranked under different definitions, is modeled on the geography explainer format Jesus asked me to follow. The narration scripts in this repo are original writing in that format. No narration text was copied from any video.
