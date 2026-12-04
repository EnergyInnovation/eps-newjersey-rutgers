# To-dos: Rutgers' New Jersey inputs on EPS 4.0.6

**Goal.** Run Rutgers' customized New Jersey model on EPS 4.0.6. The base is EI's published 4.0.6
New Jersey data. Rutgers' customized 4.0.4 files sit on top, changed only as much as 4.0.6 needs.

**Where it stands (2026-12-04).** Branch `rutgers-4.0.6-overlay`, commit `367711c`, pushed. All three
Rutgers scenarios load and run to 2050. Nothing below has been validated against Rutgers' own results.

Open items only. Delete a row when it is done. Draft for Olivia's review; numbers quoted here come
from single runs and need checking before use.

**Columns:** `id` · `who` (`O` Olivia, `C` Claude, `W:Rutgers` waiting on Rutgers) · `item`. Each item
gives its name, why it matters, and the next step in bold.

## Rules agreed so far

- **Input files:** take Rutgers' file whole. Crop years before 4.0.6's first year. Match header and
  label wording to 4.0.6. Do not change values, and do not put 4.0.6 values back on rows Rutgers left alone.
- **Policy schedules (FoPITY):** the opposite. Keep the 4.0.6 file. Add only the rows Rutgers changed
  from EI's 4.0.4, on their calendar years, with zero in 2025 and 2026 unless the policy is on/off.
  Schedules 1 and 2 stay as published; Rutgers' scenarios use 4, 5 and 6.
- **Renewable standard:** Rutgers' policy stays on the RPS levers, not the clean electricity standard.
- **Start-year files:** convert every start-year file to a 2024 basis (Olivia, 2026-12-04). Use Rutgers' own
  forecast file for 2024 where one exists (`BCEU` for `SYCEU`); for vehicles (`SYVbT`), pull PATHWAYS data and
  replicate Rutgers' approach.
- **Power-sector natural gas price and tax:** Rutgers' values through 2024, state-eps-data from 2025.

## Done (for reference, not tracked)

- Decided 2026-12-04: `Scenario_NDC.cin` and `Repeal_Scenario.cin` are not needed.
- 123 Rutgers input CSVs and 2 workbooks copied in; 59 cropped to the 4.0.6 years; 18 relabeled only.
- FoPITY 4, 5 and 6 built (`build_fopity.py`, row log in `fopity-log.csv`).
- RPS qualifying lists set to Rutgers' lists (`BEPQSD-RQSD.csv`, `EPQSD-RQSD.csv`).
- Old qualifying-resources switch renamed in two scenario files. Every lever name in the three
  scenario files exists in the 4.0.6 model.
- One load-check run per scenario.

## A. File conversions (4.0.4 layout to 4.0.6)

| id | who | item |
|---|---|---|
| A1 | C | **Start-year EV chargers (`SYNoEVC`).** The model reads one cell as the start-year count. Rutgers' file holds their 2021 count (2,694); 4.0.6 starts in 2024 (published 4,674; Rutgers' own 2024 forecast 4,396). Wrong start value shifts charger growth. **Next: write Rutgers' own 2024 forecast value (`BNoEVC`), per the start-year rule.** |
| A2 | C | **Start-year vehicle distance (`SYAADTbVT`, 2 files).** Rutgers' values are for 2020; 4.0.6 expects 2024. Rutgers changed only the LDV and HDV rows. **Next: write the 2024 values from Rutgers' own distance forecast (`BAADTbVT`), per the start-year rule.** |
| A3 | C | **Freight ZEV standards (`BRZSPbS`, 2 freight files).** Rutgers' files end in 2050; the 4.0.6 files run to 2060. The model ran, so this may not matter. **Next: confirm the model does not read past 2050; if it does, extend with the 2050 value.** |
| A4 | C | **Start-year building energy (`SYCEU`).** Must equal `BCEU` in the start year. The CSVs are published 4.0.6 while `BCEU` is Rutgers'. **Next: rebuild from Rutgers' `BCEU` 2024 column.** |
| A4.1 | C | **Start-year vehicles (`SYVbT`, 2 files).** Rutgers' stock is on their 4.0.4 basis; 4.0.6 needs 2024. **Next: find how Rutgers built it from PATHWAYS, pull the 2024 PATHWAYS stock, and replicate.** |
| A4.2 | C | **Start-year distributed capacity (`SYDEC`).** Rutgers' file as delivered; year basis not yet checked. **Next: find Rutgers' source and its 2024 value.** |
| A5 | C | **Every cropped file: is the first kept year right?** 59 files lost their 2014-2024 columns. For each, confirm 4.0.6 reads the same years the file now holds, and that no file relied on a dropped year. **Next: check each file's `GET DIRECT` call in `EPS.mdl` against its header.** |
| A6 | C | **Files 4.0.6 reads differently.** A file can keep its name and layout while the model uses it in a new way, as happened with the RPS files. **Next: for each of the 58 folders Rutgers changed, compare the 4.0.4 and 4.0.6 equations that read it.** |
| A7 | C | **New 4.0.6 inputs with no Rutgers version.** 4.0.6 has files 4.0.4 lacked. Where one covers something Rutgers customized (clean electricity standard lists, data center load `BDCL`, new policy rows), Rutgers' intent may be missing. **Next: list files in 4.0.6 that are not in 4.0.4 and flag the ones tied to a Rutgers change.** |
| A8 | O | **Workbooks that no longer match their CSVs.** `BEPQSD`, `EPQSD` (edited by script) and every folder where Rutgers changed a CSV but the workbook is EI's 4.0.6. **Next: Olivia decides whether workbooks are updated, or a note in each folder says the CSV is the source.** |
| A9 | W:Rutgers | **Rutgers' BCEU download reverted.** Their 12-03 download replaced their 16 custom BCEU CSVs with EI's 4.0.4 originals. We kept their 10-28 custom versions. **Next: tell Rutgers and confirm which version they intend.** |

## B. Policy scenario alignment

| id | who | item |
|---|---|---|
| B1 | C | **Lever-by-lever check of each scenario file.** Names all load, but a lever can load and still do something different in 4.0.6 (new subscripts, new units, split levers). **Next: for each lever in the three `.cin` files, compare its 4.0.4 and 4.0.6 equation and its schedule row; list any that changed.** |
| B2 | C | **Schedule rows left out.** "GRA trans battery subsidy" (Schedule 4) has no 4.0.6 row and did nothing in Rutgers' 4.0.4 model either. "elec battery subsidy per output" was dropped by 4.0.6. **Next: confirm no Rutgers scenario depends on either.** |
| B3 | O | **Zero before 2027.** 192 rows in Schedule 4, 7 in Schedule 5 and 16 in Schedule 6 had 2025-2026 set to zero. The RPS row is one; published 4.0.6 lets its own RPS row start in 2026. **Next: Olivia confirms the RPS row should also wait until 2027.** |
| B4 | C | **Rounding-only rows.** 209 rows in Schedules 4-6 differ from EI's 4.0.4 by 0.001 or less and were left at 4.0.6 values, so they follow 4.0.6's ramp (starts 2027) and not 4.0.4's (starts 2025). **Next: none unless Rutgers says those rows were deliberate.** |
| B5 | C | **Plant bans treated as on/off.** "elec ban new power plants" and "...retrofits" keep Rutgers' 1 in every year, including 2025-2026. October's decision R1 kept the 4.0.6 baseline bans. **Next: check the two don't conflict.** |
| B6 | C | **Clean electricity standard running beside the RPS.** 4.0.6's baseline clean standard (4-7%) is active in every run. **Next: confirm from a run that it never binds, so it does not change Rutgers' results.** |
| B7 | C | **New 4.0.6 policies Rutgers never set.** 4.0.6 has 198 schedule rows 4.0.4 lacked. In Rutgers' scenarios they sit at defaults. **Next: list the new levers and confirm each is off in the three scenarios.** |

## C. Quality checks

| id | who | item |
|---|---|---|
| C1 | C | **Input-file existence check.** Confirms every file the model asks for is present. **Next: run the `eps-validate-inputs` skill.** |
| C2 | C | **Input data audit.** Finds CSV and workbook drift, wrong headers, year-coverage gaps and start-year mismatches. **Next: run the `eps-input-data-checks` skill and triage the flags.** |
| C3 | C | **Every Rutgers value survived.** A cell-by-cell comparison was run for the cropped files during the work, but not after the last edits. **Next: rerun it against NJ-DEP `cee0e4f` and save the result here.** |
| C4 | C | **Baseline run sanity.** One baseline run compared with published 4.0.6 New Jersey, sector by sector, to see what Rutgers' inputs move and whether anything looks broken. **Next: run and tabulate.** |
| C5 | C | **Web app build check.** `WebAppData.xlsx` is still the published 4.0.6 file and does not list Rutgers' scenarios. **Next: run the `eps-build-check` skill once the scenarios are final.** |
| C6 | O | **Unexplained change in the 4.0.4 repo.** `WebAppData.xlsx` on NJ-DEP shows as modified (34 bytes). **Next: Olivia discards or commits it.** |

## D. Calibration

| id | who | item |
|---|---|---|
| D1 | C | **Renewable share in the first years.** Achieved share is 2.5% in 2025 against 22.5% required; Rutgers' 4.0.4 model reaches 17.9% in 2025. 4.0.6 starts with 1.4 TWh of solar where 4.0.4 has built 9.7 TWh by then. **Next: check the 2024 capacity and generation inputs against EIA data for New Jersey, including how rooftop solar is counted.** |
| D2 | C | **Vehicles.** Start-year stock x distance x fuel economy should reproduce observed fuel use. Rutgers' stock and distance are on a 2020-2021 basis; fuel economy is 4.0.6's. **Next: after A2 and A4, compare modeled 2024 transport fuel use with SEDS.** |
| D3 | C | **Buildings.** Start-year energy use (`SYCEU`) should equal `BCEU` in the start year. One is 4.0.6's and the other Rutgers'. **Next: compare them; if they differ, bring Olivia the options.** |
| D4 | C | **EV sales share in 2025.** The technology shareweights (`TTS`) are 4.0.6's, solved against 4.0.6 costs and stock. Rutgers' stock and prices may move the 2025 EV share off the observed value. **Next: read the 2025 EV sales share from a baseline run and compare with observed.** |
| D5 | C | **Fuel-production adjustment.** Rutgers' industry fuel use (`BIFUbC`) changes fuel demand, which the model reconciles with production. **Next: read the adjustment from a baseline run; calibrate only if it is large.** |
| D6 | O | **Data centers.** Rutgers' commercial `BCEU` electricity includes data centers, and 4.0.6 adds data center load separately (`BDCL`), so they may be counted twice. EI-side issue, not for Rutgers. **Next: Olivia decides whether to apply October's fix (R9) here.** |

## E. Validation against Rutgers

| id | who | item |
|---|---|---|
| E1 | C | **Against Rutgers' 4.0.4 results.** Compare emissions, electricity, vehicles and buildings by scenario with their 4.0.4 runs and their results workbook. First look: 2050 emissions 51.7 / 31.6 / 31.2 MMT in 4.0.6 against 61.1 and 35.9 (Current Policy, High Electrification) in 4.0.4. **Next: full comparison table with every gap over 10% explained.** |
| E2 | C | **Against PATHWAYS.** Rutgers built their inputs to match their PATHWAYS modeling. **Next: reuse October's comparison (`_stash/.../pathways-comparison`) on the new runs.** |
| E3 | W:Rutgers | **Open questions from Rutgers' 10-28 reply.** RPS basis, clean standard in High Electrification, 2022 reliability builds. **Next: Olivia answers; see T13.1 in the personal list.** |

## F. Documentation and hand-off

| id | who | item |
|---|---|---|
| F1 | C | **README and decisions.** A short README for this folder and a `decisions.md` recording the rules above and the rejected alternatives. **Next: draft after sections A and B settle.** |
| F2 | C | **Changelog for Rutgers.** What changed between their 4.0.4 files and this model, limited to what affects their data. **Next: draft from `fopity-log.csv` and the layout scripts' output.** |
| F3 | O | **`_pathways/`, `source-data/` and `EI-working files/`.** The first two are untracked; the third holds EI's set-aside PATHWAYS transport inputs. **Next: Olivia decides what is kept in this branch.** |
| F4 | O | **Merge path.** The branch is one commit ahead of `develop`; `main` on GitHub has one line-endings commit this branch lacks. **Next: Olivia decides when and where this merges.** |
