# HistoTrace · Morphology-first diagnostic graphs

Research implementation of organ-specific, answer-conditioned diagnostic question graphs for computational pathology. This revision replaces diagnosis-first routing with morphology-first routing across breast, lung, brain, uterus and esophagus. It is not a clinical decision support system or a reproduction of the original annotation protocol.

## Design

1. **Orientation:** establish organ context and assess tissue architecture.
2. **Morphological evidence:** choose subsequent questions from observed architecture, invasion, gland formation, keratinization, necrosis or other relevant findings.
3. **Diagnostic hypothesis:** only after morphology, obtain an independent reviewed hypothesis; never copy a report disease label into the early graph.
4. **Characterization:** assess applicable subtype-specific features, grade and invasion.
5. **Synthesis:** summarize collected evidence; unresolved findings and branches remain provisional.

![Lung diagnostic graph](figures/lung.svg)

Graph colors: gray = orientation, green = morphology, amber = hypothesis, blue = characterization, pink = ancillary review, gray-blue = synthesis. Unlabeled edges are unconditional. `default` means any other accepted answer; `unknown` is the fallback for missing values. A provisional edge is not a negative finding. The figures are rendered from the exact JSON, not manually drawn.

## Files

- `templates/`: five JSON graphs, one per organ; all template answers are null.
- `figures/`: SVG, PNG and editable Graphviz DOT for each graph.
- `generate_templates.py`: source definition for all five graphs.
- `route.py`: graph traversal, evidence-linked hypothesis gate, path enumeration and request generation.
- `pipeline.py`: exact slide matching, cohort preparation, report extraction, conservative legacy replay, dataset assembly and audit.
- `examples/`: synthetic examples, no patient records.
- `graph_statistics.json`: theoretical graph topology statistics.
- `legacy_replay_audit.json`: aggregate-only results from offline replay on the supplied original data.
- `tests/`, `validation.txt`: software tests and results.

## Quick start

Python 3.10+; no third-party Python packages. Graphviz `dot` is needed only for rendering.

```bash
python generate_templates.py
python render_graphs.py
python route.py
python -m unittest discover -s tests -v
python route.py --organ Lung --attributes examples/lung_attributes.json --output examples/lung_cot.json
```

## Dataset construction

Keep original reports and legacy CoT under a local, non-versioned `data/` directory. The legacy file supplies cohort IDs, split, organ and project metadata; it is not required as a source of hypotheses. For a new cohort, provide the same split-keyed manifest directly.

```bash
python pipeline.py manifest data/raw.json data/legacy_cot.json outputs/cohort.json
python pipeline.py requests data/raw.json outputs/cohort.json outputs/requests.json
```

Extract explicit report-supported candidate attributes using a chosen local or authorized API endpoint. Do not send patient text to an external service without authorization. API use is optional and has not been tested with a live model in this release.

```bash
export HISTOTRACE_API_KEY='...'
python pipeline.py extract outputs/requests.json outputs/attributes.json --model YOUR_MODEL --endpoint YOUR_CHAT_COMPLETIONS_URL
```

For offline testing instead:

```bash
python pipeline.py replay data/raw.json data/legacy_cot.json outputs/attributes.json
```

The replay only accepts legacy values already in the permitted vocabulary and whose evidence occurs verbatim in the raw report; negative values need explicit negation in their evidence. It does not infer architecture from `Described`, map tumor labels to morphology, or reuse a historical diagnosis as an independently reviewed hypothesis. These lexical checks do not establish clinical truth or slide-level validity.

```bash
python pipeline.py build data/raw.json outputs/cohort.json outputs/attributes.json outputs/cot.json
python pipeline.py audit outputs/cot.json
```

## Evidence completion and reviewed hypotheses

For each pending node, gather WSI evidence (or appropriate ancillary information), retain the source and provenance, and update the corresponding entry of `attributes`. The key is the node ID, not necessarily its attribute ID. Keep different observations independent when a finding is re-examined on another path.

Example reviewed hypothesis entry (synthetic):

```json
{"value":"Adenocarcinoma","source":"expert_review","evidence":"Reviewed glandular morphology","support_nodes":["gland_formation","growth_pattern"]}
```

The hypothesis gate requires at least two visited, non-indeterminate morphology nodes linked by the reviewer. This is a conservative **software guard**, not a validated clinical diagnostic criterion. The gate checks structural provenance, not medical sufficiency. Reviewers must resolve conflicting findings and use appropriate ancillary tests. `ancillary` is supported as an additional review source, but the pipeline does not run ancillary tests. A report-derived historical diagnosis may be kept separately as an evaluation reference; never use it to backfill a missing visual observation. Brain hypotheses deliberately describe morphology rather than claim a current integrated WHO diagnosis from H&E alone. Historical WHO grades are kept as report-derived attributes, not reclassified.

Re-run `build` after supplying reviewed/visual attributes. Unknown routing remains provisional, and all downstream next-question supervision is masked after a provisional branch. The terminal answer is an evidence dictionary, not an automatically inferred clinical diagnosis. The graph does not automatically generate ROI coordinates, run feature extraction, or perform expert review. Report evidence and visual evidence must be audited independently; an exact textual match does not prove the finding is visible in the current WSI.

## Limitations and release status

The graphs contain 93 nodes and 116 distinct theoretical node sequences across five organs. Theoretical paths include combinations that may not be biologically plausible. They are a topology count, not 116 clinically established workflows. The five graphs cover selected common carcinoma/glial morphology tasks rather than every organ pathology, rare diagnosis, staging requirement or clinical guideline. Suggested magnifications are annotation priors, not validated fixed observation requirements. No new clinical labels have been inferred from the legacy diagnosis labels. New morphology nodes require new extraction/visual review. See `docs/design.md` for the rationale and reading references. The offline replay successfully routes all 2,671 supplied records, but all remain provisional because the old architecture field lacks the new routing vocabulary. Only aggregate statistics are included. No WSI features, raw reports, case IDs or submitted manuscript are distributed here. License to be selected by the author; use a private/anonymous repository during double-blind review as applicable.
