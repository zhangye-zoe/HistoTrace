# HistoTrace

**Diagnosis-specific, evidence-grounded pathology reasoning**

HistoTrace is a research dataset and construction framework for multi-scale diagnostic reasoning in H&E whole-slide images. Version 4.0 introduces diagnosis-specific annotation routes with independently supported morphological observations.

[Interactive Explorer](https://zhangye-zoe.com/HistoTrace/explorer/) · [Dataset guide](data/README.md) · [Templates](templates/) · [Statistics](statistics/graph_summary.json) · [Diagrams](diagrams/)

## Dataset and current status

| Organ | Cases | Diagnosis routes | Observation nodes | Routed report candidates | Records with supported observations |
|---|---:|---:|---:|---:|---:|
| Breast | 855 | 8 | 56 | 705 | 325 |
| Lung | 807 | 5 | 51 | 624 | 390 |
| Brain | 460 | 7 | 67 | 388 | 136 |
| Uterus | 437 | 6 | 48 | 394 | 143 |
| Esophagus | 112 | 4 | 36 | 70 | 36 |

The original 2,671 WSI–report pairs span eight TCGA projects. Source splits are 1,877 train, 271 validation and 523 test. Generated report-candidate training counts: {"train":746,"val":83,"test":201}. These are not visually verified CoTs. Conflicting or unclassified reports remain in the unresolved route. No TCGA project label is used to select a diagnosis.

## Construction and inference

1. Route each report to a diagnosis-specific annotation template, or the unresolved route.
2. Extract explicitly supported report attributes with exact source spans. Keep conflicting evidence separately.
3. Traverse ordered observations; activate conditional nodes only when their prerequisite is supported. Send unsupported nodes for visual review.
4. Verify H&E observations and RoIs before promoting them to final CoT supervision. Do not infer morphology from a diagnostic label.

The report diagnosis is a **construction-only target**. In WSI inference, the ground-truth route must not be provided to the model. The explorer demonstrates route-conditioned annotation, not automatic diagnosis. Brain routes are historical morphology categories rather than modern integrated WHO diagnoses.

## Quick start

```bash
git clone https://github.com/zhangye-zoe/HistoTrace.git
cd HistoTrace
node build_dataset.mjs
python -m http.server 8000
```
Open http://localhost:8000/explorer/. See [data/README.md](data/README.md) for the data layout and limitations.

## Acknowledgments

We thank [HistGen](https://github.com/dddavid4real/HistGen) for the source WSI-report pairs ([MICCAI 2024 paper](https://doi.org/10.1007/978-3-031-72083-3_18), [dataset](https://huggingface.co/datasets/david4real/HistGen)) and the [REG² Challenge](https://reg2026.grand-challenge.org/) organizers for their contributions to structured diagnostic reasoning. Please cite the original sources and comply with their data access terms.
