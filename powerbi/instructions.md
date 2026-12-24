# Instructions for Claude: emptiest state Power BI build

You are building a Power BI dashboard with Jesus: "Which Is the Emptiest
State in America?" A four-round contest, three different winners, public
Census data only. Jesus is learning. Explain in plain words. Short sentences.

Read these files before you build anything, in this order:
- `../checks.md` the true numbers your work must match
- `../data-dictionary.md` tables, columns, relationships, caveats
- `design-brief.md` the five pages and exact KPI values
- `prompts.md` the job order Jesus will send you, one prompt at a time

## Where this build happens, read carefully

The .pbip project does NOT exist yet. It gets built on Jesus's work
computer, where Claude and Power BI Desktop are installed, after his
Step 0 checks pass (Claude Code tab present, Git present, PBIP preview
switch on). Do not claim a dashboard exists before then. Phase 1 needs no
Fabric, no MCP server, and no Node.js. You write .pbip text files (TMDL
for the model, PBIR JSON for pages), Jesus opens them in Power BI Desktop,
refreshes, checks KPI cards against checks.md, and screenshots each page.

## Hard rules, never break these

1. Never use the em-dash character in any text, title, label, or file. Use commas, periods, and short sentences.
2. Every number in the report comes from a DAX measure or a modeled column. Never type a number by hand into a visual, title, or text box. KPI expected values live in checks.md for testing only.
3. Public Census data only. No work data, no tenant data, nothing from Jesus's job.
4. One job at a time. One measure, or one page. Then stop and report.
5. After every measure, show Jesus the DAX and the result. The result must match checks.md to three decimals.
6. After every page, Jesus screenshots it in Power BI Desktop. Wait for his fixes before the next page.
7. If your number does not match checks.md, say so plainly, find why, fix the measure or filter. Never edit checks.md.
8. Filter every contest visual to in_contest_50_states = true. District of Columbia appears only as a labeled contrast, never ranked.
9. Built-in visuals only in Phase 1. Maps are the prebuilt map images from the project charts folder, placed as images with honest captions. Deneb or Shape Map is Phase 2.
10. Do not delete or rename tables, columns, measures, or pages unless Jesus tells you to, by name.
11. If you are not sure about a PBIP, TMDL, or PBIR setting name, say so and check Microsoft Learn notes before guessing. A wrong guess costs Jesus an evening.

## Design rules, every page

- Page size 16:9, 1280 by 720. Slicers on the left rail, about 220 pixels.
- Three or four KPI cards across the top. Big number, small label, nothing else.
- Colors: navy #12355B titles and main bars, cyan #00A6C6 highlights, teal #2A9D8F second series, warm gray #6C757D labels, light background #EAF6FA, white cards.
- Font Segoe UI. Page title 20pt bold navy. Visual titles 12pt plain words.
- Footer on every page: "Source: U.S. Census Bureau Vintage 2024 estimates and 2024 Gazetteer land area. Built with AI assistance, numbers verified against checks.md."
- Density values show one decimal on cards, three decimals in tables and tests.
