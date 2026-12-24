# Exact prompts to copy into Claude, in order

Send one prompt at a time. Wait for the answer. Check the number or the
screenshot. Then send the next. Never paste two prompts at once.

Before Prompt 1, Step 0 checks on the work computer:
1. Claude Code tab present in the Claude app. It needs a paid Claude plan.
2. Git installed. If not, that is an IT request, report it before building.
3. Power BI Desktop PBIP preview switch on: File, Options and settings,
   Options, Preview features, Power BI Project (.pbip) save option.
4. This project folder copied to the work computer, modeled CSVs included.

If any check fails, stop and report which one. Do not build around it silently.

---

## Prompt 1, read the harness, change nothing

```
Read these files: checks.md, data-dictionary.md, powerbi/instructions.md, powerbi/design-brief.md. Then tell me in plain words: 1) the five modeled tables and row counts you expect, 2) the four round winners and their exact values, 3) the relationships you will create. Do not create or change any file yet. Never use the em-dash character.
```

Good answer: dim_state 51, dim_county 3,144, dim_round 4,
fact_county_population 3,144, fact_state_rounds 200. Winners Alaska,
Wyoming, Nevada, Alaska with values 1.296, 12.932, 13.064, 85.930.

## Prompt 2, build the model only

```
Create the .pbip project for this dashboard. Load the five CSVs from data/modeled as tables named exactly dim_state, dim_county, dim_round, fact_county_population, fact_state_rounds. Keep county_geoid and state_geoid as text. Create the four relationships listed in data-dictionary.md. Hide key columns from report view. Do not create measures or pages yet. Show me the table and relationship list when done.
```

Check: five tables, geoids still text with leading zeros, DC row present
in dim_state with in_contest_50_states false.

## Prompt 3, first measures, the moment of truth

```
Create these measures exactly as design-brief.md defines them: County Count, Empty County Count, Round Metric. Then test them and show me results: County Count must be 3,144. Empty County Count must be 70. Round Metric for Alaska round 1 must be 1.296. If any number differs, stop and tell me why before continuing.
```

Do not continue until all three match. This is the same gate as the
affordable housing kit Prompt 3.

## Prompt 4, winner measures

```
Add a Winner Name measure and a Winner Value measure per round from fact_state_rounds where is_winner is true. Test all four rounds and show me: round 1 Alaska 1.296, round 2 Wyoming 12.932, round 3 Nevada 13.064, round 4 Alaska 85.930. Stop if any value differs.
```

## Prompts 5 to 9, one page at a time

Send this shape five times, changing only the page number and name:

```
Build Page 1 only, Round 1 raw density, exactly as design-brief.md says. Built-in visuals only, map as the prebuilt image with its honest caption. Filter contest visuals to in_contest_50_states = true and round_number = 1. Then stop. I will open it in Power BI Desktop, refresh, check KPI cards against checks.md, and send you a screenshot with fixes.
```

Pages in order: 1 Round 1, 2 Round 2, 3 Round 3, 4 Round 4, 5 Verdict.
After each screenshot, send exact fixes, one page at a time. Never start
the next page with known wrong numbers on the current one.

## Prompt 10, final verification

```
List every KPI card value on all five pages next to its checks.md value. Flag any mismatch plainly. Confirm the footer source line is on every page, no em-dash character exists anywhere in the project, and District of Columbia is never ranked. Do not change anything in this step.
```

Then in Power BI Desktop: Save As .pbix for sharing. Commit the .pbip
folder to GitHub so the dashboard is versioned like code.

## Rescue prompts

- Wrong number: "That value does not match checks.md. Show me the DAX, the filters in context, and which rows are included. Fix the measure, never the check file."
- Guessed setting: "You guessed a PBIP setting name. Stop, check Microsoft Learn for the exact name, show me the source, then apply it."
- Map temptation: "Phase 1 maps are prebuilt images only. Do not add custom visuals, Deneb, or Shape Map yet. Note it as Phase 2."
- Scope creep: "That was not in the design brief. Remove it and return to the page plan. One job at a time."
