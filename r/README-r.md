# R starter note: emptiest state

Status: dataset ready, R Markdown report not built yet. It comes after the
Power BI build, per the replication plan. This note fixes the contract now
so the R report cannot drift from the verified numbers.

## The contract

- The .Rmd reads only the five CSVs in `../data/modeled/`. Never raw files,
  never hand-typed numbers.
- It must reproduce every value in `../checks.md`: winners Alaska,
  Wyoming, Nevada, Alaska; values 1.296, 12.932, 13.064, 85.930;
  3,144 county equivalents; 70 counties under 1 per sq mi.
- geoid columns read as character, leading zeros preserved
  (readr col_types or col_character).
- Contest tables filter in_contest_50_states to TRUE. DC is contrast only.
- Caveats stated in the report: July 1, 2024 estimates not a headcount,
  county geography coarse, land only water excluded.

## Packages

tidyverse (readr, dplyr, ggplot2), knitr, rmarkdown. Optional later: sf
for county maps if geometry joins cleanly, Phase 2.

## Where to run

Local RStudio if installed. Posit Cloud as the fallback if the laptop
struggles, upload the modeled CSVs and the .Rmd, knit to HTML there.
Done means: knits with 0 errors, headline table matches checks.md,
charts tell the same four-round story.
