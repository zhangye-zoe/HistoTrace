# HistoTrace · Dataset construction

## Current PathSCAN configuration

See [Conditional Graph 1.0](conditional/README.md) and [graph templates](../templates/conditional/). The new builder reorganizes the original CoT JSON, not the raw WSI–report dataset. Existing v5 files below remain unchanged and are not the current PathSCAN training data.

## Historical v5.0 configuration

[Project overview](../README.md) · [Canonical templates](../templates/) · [Graph validation](../statistics/validation.md)

## Canonical graph

Each organ template contains a `graph` object with a shared `start_node`, `nodes`, `groups`, `terminal_ids` and a `source_node_map` covering all v4 observations. For every question, `answer_options` defines the vocabulary and `next_question[answer]` defines the exact next node. Review nodes also have `answer_guards`: these encode minimum evidence conditions for selecting a provisional endpoint. Other and indeterminate are unguarded. Graphs are acyclic. The retained `routes` and source `nodes` are legacy **report-extraction plans** only; they cannot select a route during image inference. Graph version 5.0 has 236 questions, 1,018 answer transitions and 37 terminal IDs across five organs.

## Data layout

| Path | Purpose |
|---|---|
| `original_anotation.json` | Original 2,671 source records; immutable. |
| `summary.json` | Source cohort and v5 graph annotation status. |
| `attributes/{organ}.json` | Legacy report extraction and graph-node evidence candidates; explicit source offsets. |
| `candidate_paths/{organ}.json` | One image-first candidate per source WSI, shared entry, contiguous prefix and next unresolved question. |
| `training/{train,val,test}.jsonl` | Auxiliary report-candidate records; NOT final verified CoT data. |
| `../statistics/{organ}_paths.json` | Complete graph answer maps and separate report route counts. |

## Candidate schema and safeguards

- `steps` in candidate_paths and `observations` in training JSONL represent only a contiguous prefix from the shared root. Each step contains node ID, question, selected answer, next question ID, magnification and supervision provenance. A missing or conflicting report answer stops traversal. `next_question` gives the next question requiring visual review. `terminal_id` remains null in this report-only build.
- `report_annotation_plan` and `report_candidate_observations` retain the prior diagnosis-conditioned report supervision separately; these are sparse candidate observations, not an actual graph trace. Their legacy IDs are mapped to canonical graph nodes. The report route/target is annotation metadata, never a model input. Do not treat successive sparse observations as direct edges.
- `graph_evidence` contains explicit report evidence for graph questions independently of the report diagnosis route. Evidence spans are exact UTF-16 character offsets. Report support does not establish WSI-level presence; visually verify each slide and ROI. No unobserved answer is filled in from diagnosis, no missing answer is interpreted as absence, and no report-only review node chooses a terminal.
- Source splits remain immutable; the image_path spelling is retained. Reports, report target IDs and source TCGA project labels are not inference inputs. Only the known organ and observed morphology may determine graph traversal. Actual WSI/ROI inspection, expert review, and feature availability audit are required before publication/training on completed paths.

## Report-only rebuild

| Split | Auxiliary records |
|---|---:|
| Train | 749 |
| Val | 83 |
| Test | 202 |
| Total | 1,034 |

Only 7 cases (14 steps) currently have a nonempty contiguous report-supported graph prefix. No complete paths are generated without visual verification. This is a limitation of the available report evidence and extraction rules, not a claim that other cases lack morphology. The templates and guards are proposed research design, not clinically validated rules.

Run `node build_dataset.mjs` (Node 18+) to validate all canonical graphs, regenerate data/statistics/SVGs and bundle the Explorer from its layout and app sources. `python build_templates.py` is a wrapper. Automated tests do not establish clinical validity.
