# AI and Trust, Part 3: Inside real AI health conversations

Interactive slides from the Healogix Behavioral Science Q4 Pulse 3 (November 2026). Hover over or tap any chart to see the numbers and example excerpts from the conversations behind it.

**Live pages**

- Home: https://denicia-fae-healogix.github.io/Q4_pulse_3_ai_healthcare_conversations/
- Part 3A, What did people ask AI?: https://denicia-fae-healogix.github.io/Q4_pulse_3_ai_healthcare_conversations/part3a/
- Part 3B, What did AI say back, and what did people do with the advice?: https://denicia-fae-healogix.github.io/Q4_pulse_3_ai_healthcare_conversations/part3b/

The old `/part3/` address redirects to Part 3B.

## What is in this repo

| Folder | What it holds |
|---|---|
| `index.html` | Landing page that links to both slide sets |
| `part3a/`, `part3b/` | The interactive slide pages (built files, do not edit by hand) |
| `part3/` | Redirect from the original Part 3 address to `part3b/` |
| `data/public/` | Summary counts and averages that feed the pages. No respondent IDs, no conversation text |
| `build/` | Python scripts that turn `data/public/` into the pages, plus the shared page template |
| `scripts/` | The R and Python analysis pipeline (00 to 09b) |
| `decks/` | PDF versions of the two Canva carousels (no hover) |
| `codebook/` | How each conversation was coded (Excel workbook and Markdown copy) |

## Data privacy

This repo is public. It holds **no respondent-level data**: no Prolific IDs, no pids, no full conversations. The analysis scripts read the private files from a local project folder that is never committed (`.gitignore` blocks `.csv` and `.xlsx` files). Chat excerpts on the pages were picked by hand from everyday topics, trimmed, with spelling lightly corrected and identifying details left out.

## Rebuilding the pages

Requires Python 3.9+ (pandas only for the export steps).

**Part 3A and Part 3B are built separately and never share files.** Each part has its own build script, page template, data file and copy of the "Parts 1 and 2" slide, so rebuilding or changing one cannot change the other. If the Part 3B build ever fails, the Part 3A page keeps working as it is.

| | Part 3A (frozen, November 2026) | Part 3B (December 2026 deck) |
|---|---|---|
| Page | `part3a/index.html` | `part3b/index.html` |
| Build script | `build/build_part3a.py` | `build/build_part3b.py` |
| Template | `build/template_part3a.html` | `build/template_part3b.html` |
| Parts 1 and 2 slide | `build/prior_pulses_part3a.py` | `build/prior_pulses_part3b.py` |
| Data | `data/public/part3a_summary.json` | `data/public/part3b_summary.json` |
| Refresh the data (your computer only) | `build/export_part3a_summary.py` | `build/export_part3b_summary.py` |

```bash
# Part 3A: only if the coded data changed (the second file is optional; it adds the drug-class counts)
python build/export_part3a_summary.py "C:/path/to/05_Q4_3_conversations_wide_deid_coded_v3.csv" "C:/path/to/10_Q4_3_med_asked_vs_recommended.csv"
python build/build_part3a.py

# Part 3B: only if the numbers changed. Knit scripts 13 and 14 first, then:
python build/export_part3b_summary.py "C:/path/to/13_Q4_3_shared_base_summary.csv" "C:/path/to/14_Q4_3_what_people_did_summary.csv" "C:/path/to/PRIVATE_14_quotes_by_action.csv"
python build/build_part3b.py
```

The Part 3B export reads the PRIVATE file only to count who followed the AI's advice in each action group; it writes counts only. Every Part 3B chart uses the same base of 48 people.

Retired files (no longer used by either build, safe to delete): `build/template.html`, `build/prior_pulses.py`, `build/export_actions_summary.py`, `build/export_ask_vs_ai_summary.py`.

Then commit and push.

## Running the analysis scripts

Set `project_root` (R) or `PROJECT_ROOT` (Python) at the top of each script to your local project folder, which holds the private data. Run in order: `00` rename variables, `01` split conversations, `06` binary categories, `07` group comparisons, `08a` (Part 3A) and `08b` (Part 3B) deck figures and number checks, then `09a` (pulls out the goal answers for coding) and `09b` (goal results). The December Part 3B page comes from `13` (shared-base reruns) and `14` (what people did), both on the same base of 48.

08a and 09b read `05_Q4_3_conversations_wide_deid_coded_v3.csv` (the v2 file plus the v3 question-type split and health areas; see section 4b of the codebook).

The 07, 08a, 08b and 09b reports have interactive charts: hovering shows the numbers and example messages or goal answers. Those examples are real excerpts, so the knitted reports stay in your local `output/` folder and never go in this repo.

## Team

Behavioral Science at Healogix: Denicia Aragon Espinosa and James Dunlea, Ph.D.
