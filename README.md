# HistoTrace

**Multi-scale, answer-conditioned reasoning for H&E whole-slide images**

HistoTrace is a research dataset and construction framework for multi-scale morphological reasoning.

## Current PathSCAN configuration: Conditional Graph 1.0

[Conditional Explorer](https://zhangye-zoe.com/HistoTrace/explorer/conditional/) · [Original / REG² / v5 / v6 comparison](https://zhangye-zoe.com/HistoTrace/explorer/comparison/) · [Graph templates](templates/conditional/) · [Validation](statistics/conditional_validation.json)

The current PathSCAN configuration minimally reorganizes the original 2,671 report-derived CoTs into 18 answer-conditioned task sequences: Breast 3, Lung 3, Brain 3, Uterus 4 and Esophagus 5. It retains original task IDs, magnifications and source answers; equivalent question variants share a canonical source wording. Routing uses predicted answers at inference, not ground-truth histology, project or route labels. NaN is missing supervision. The graph is a research proposal, not a clinically validated algorithm.

```bash
node build_conditional.mjs /path/to/spdr_2671_cot_qa_chain_v3.json data/conditional/generated
```

This creates new CoT JSON and split files. The exact migrated dataset is delivered separately to the project owner; no source or historical files are overwritten. See [conditional data notes](data/conditional/README.md).

## Historical image-first proposal (v5)

Version 5.0 unifies diagnosis-specific observation templates into one directed acyclic decision graph (DAG) per organ. A known organ and image observations are sufficient to navigate the graph: a report diagnosis is never needed to choose a next question.

[v5 Explorer](https://zhangye-zoe.com/HistoTrace/explorer/) · [Dataset guide](data/README.md) · [Canonical templates](templates/) · [Statistics](statistics/graph_summary.json) · [SVG graphs](diagrams/)

## Graph structure and cohort

| Organ | WSI–report pairs | Graph questions | Answer edges | Morphology endpoints (incl. fallbacks) | Legacy observation nodes mapped |
|---|---:|---:|---:|---:|---:|
| Breast | 855 | 57 | 242 | 9 | 56 |
| Lung | 807 | 52 | 220 | 6 | 51 |
| Brain | 460 | 41 | 183 | 8 | 67 |
| Uterus | 437 | 49 | 205 | 8 | 48 |
| Esophagus | 112 | 37 | 168 | 6 | 36 |
| **Total** | **2,671** | **236** | **1,018** | **37** | **258** |

Questions include the common entry and evidence-review nodes. Every question answer has exactly one explicit destination; terminals have no outgoing edges. Other morphology and indeterminate are available endpoints. Review guards are conservative, proposed minimum evidence constraints, not sufficient or expert-validated clinical diagnostic criteria. Brain endpoints are historical H&E morphology categories, not integrated molecular WHO diagnoses. See [validation notes](statistics/validation.md).

## Construction and inference

1. Start at the organ graph's shared low-power morphology question. Follow `next_question[answer]` using only observations made on the WSI and ROIs.
2. Record question, answer, next question, magnification and independently verified visual evidence; use explicit unknown options where relevant. Conditional branches are encoded as answer transitions, not diagnosis shortcuts.
3. The final review selects a provisional morphology endpoint compatible with accumulated observations. A report diagnosis may be used as an annotation target for review, not as an inference input or a forced path.
4. Report evidence extraction produces sparse candidate supervision and the contiguous graph prefix (which stops at the first missing or conflicting answer). Do not concatenate unsupported sparse observations into CoTs. Verify slide/ROI correspondence before promoting any path to final training supervision.

The source contains 2,671 WSI–report pairs across eight TCGA projects (1,877 train / 271 val / 523 test). The current report-only rebuild has 7 cases with a nonempty contiguous graph prefix (14 transitions), zero complete expert-verified paths, and 1,034 auxiliary report-candidate records (749/83/202). These numbers are not visual annotation completion rates. The other cases require image review beginning at the shared root.

## Quick start

```bash
git clone https://github.com/zhangye-zoe/HistoTrace.git
cd HistoTrace
node build_dataset.mjs
python -m http.server 8000
```

Open http://localhost:8000/explorer/. Select an organ and optionally highlight an endpoint. Highlighting does not influence the simulator. The Explorer, generated diagrams and data builder use the same canonical graph. See [data/README.md](data/README.md) for schema changes and limitations.

## Acknowledgments

We thank [HistGen](https://github.com/dddavid4real/HistGen) for the source WSI-report pairs ([MICCAI 2024 paper](https://doi.org/10.1007/978-3-031-72083-3_18), [dataset](https://huggingface.co/datasets/david4real/HistGen)) and the [REG² Challenge](https://reg2026.grand-challenge.org/) organizers for their contributions to structured diagnostic reasoning. Please cite the original sources and comply with their data access terms.
