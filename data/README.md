# HistoTrace · Dataset construction (v4.0)

[Project overview](../README.md)

## Cohort and routing

| Organ | Cases | Diagnosis routes | Observation nodes | Routed report candidates | Records with supported observations |
|---|---:|---:|---:|---:|---:|
| Breast | 855 | 8 | 56 | 705 | 325 |
| Lung | 807 | 5 | 51 | 624 | 390 |
| Brain | 460 | 7 | 67 | 388 | 136 |
| Uterus | 437 | 6 | 48 | 394 | 143 |
| Esophagus | 112 | 4 | 36 | 70 | 36 |

The original annotation is immutable. Diagnosis routing prioritizes explicit histology fields, diagnosis sections, then microscopic sections; ambiguous, missing or conflicting matches are unresolved. Rules are deliberately conservative and are **not expert-validated**. Historical brain labels are annotation categories only; molecular status and integrated WHO entities cannot be derived from H&E alone.

## Data layout

| Path | Purpose |
|---|---|
| `original_anotation.json` | Original 2,671 source reports and WSI IDs, unchanged |
| `summary.json` | Cohort metadata and v4 annotation status; old CoT-match counts removed |
| `attributes/{organ}.json` | Case-level diagnosis candidates and extracted answers with exact report character spans (zero-based, end-exclusive UTF-16 indices) |
| `candidate_paths/{organ}.json` | Every case, ordered template steps, applicability and visual review queue |
| `training/{train,val,test}.jsonl` | Routed report candidates with at least one supported observation; split is inherited from the source |

## Evidence and applicability

A supported answer must match the node vocabulary and have explicit textual evidence or a narrowly defined report entailment. Report support does not establish that the feature appears in the indexed WSI. No missing answer is imputed from diagnosis; absent means an explicit negative report finding, not missing evidence. Each candidate path has one of five step statuses: supported, pending_visual, conditional_pending, not_applicable, conflict. Conditional steps are never treated as supported without a supported prerequisite. Unsupported answers are omitted rather than stored as null. Extracted evidence is retained separately even when a condition is pending. Every diagnosis conclusion remains unverified.

Training JSONL contains only report-supported observations in template order. These are sparse observation supervision, not contiguous verified reasoning chains; do not treat adjacent retained observations as direct template transitions. target_route_id is a target label, not a model input. Never use reports or ground-truth routing labels as test-time inputs. Unresolved routes and records with no supported observations are excluded from the report-candidate training subset but remain in full case files. The source image_path spelling is preserved for compatibility; resolve it against actual image storage. Review report extraction, slide/ROI correspondence, patient-level split integrity and feature availability before training or publication.

## Rebuild

Run `node build_dataset.mjs` from the repository root (Node.js 18+). It regenerates candidate attributes, paths, report-candidate split files, statistics and SVG diagrams from canonical templates. Automated checks verify source count, ID uniqueness, organ/project compatibility, answer vocabulary, condition order and exact source evidence offsets. The current source has 2,671 unique patient barcodes and zero across-split patient barcode overlaps. The rebuild also refreshes the Explorer embedded templates and candidate examples. Automated checks do not establish clinical correctness or visual validity.

## Acknowledgments

See [project overview](../README.md#acknowledgments).
