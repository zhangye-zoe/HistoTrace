# HistoTrace: Morphology-Guided Diagnostic Reasoning

[![GitHub Stars](https://img.shields.io/github/stars/zhangye-zoe/HistoTrace?style=flat&logo=github)](https://github.com/zhangye-zoe/HistoTrace/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/zhangye-zoe/HistoTrace?style=flat&logo=github)](https://github.com/zhangye-zoe/HistoTrace/network/members)
[![Status](https://img.shields.io/badge/Status-Under_Development-blue)](#progress)
[![Interactive Demo](https://img.shields.io/badge/Demo-Path_Explorer-256394)](#interactive-demo)
[![Dataset](https://img.shields.io/badge/Dataset-2%2C671_WSIs-568D80)](#dataset)

**HistoTrace** is a pathology reasoning dataset and construction framework under development for evidence-grounded, multi-scale diagnostic reasoning in H&E-stained whole-slide images (WSIs). It organizes morphological observations into organ-specific, answer-conditioned chains of thought (CoTs), progressively integrating visual evidence before reaching a provisional diagnostic conclusion.

**[Interactive Explorer](#interactive-demo) · [Dataset Construction](./data/README.md) · [Diagnostic Templates](./templates/) · [Diagnostic Graphs](./diagrams/) · [Graph Statistics](./statistics/graph_summary.json)**

## 🌟 Highlights

- **Evidence-first reasoning:** morphological observations precede diagnostic conclusions.
- **Organ-specific question graphs:** five diagnostic templates with categorical answers and answer-conditioned transitions.
- **Multi-scale visual grounding:** diagnostic attributes associated with preferred observation scales from 5× to 40×.
- **Report-grounded supervision:** explicit report evidence is retained, while missing attributes remain unresolved until visual verification.
- **Interactive path exploration:** a bilingual browser-based simulator for inspecting questions, candidate answers, and evolving diagnostic paths.

## Progress

> ℹ️ HistoTrace is under active development. The current templates represent candidate diagnostic graphs rather than clinically validated reasoning annotations.

- [x] Curated 2,671 WSI–report pairs across five organs and eight TCGA projects.
- [x] Constructed organ-specific diagnostic templates and visualized their graph structures.
- [x] Implemented the interactive diagnostic path explorer (local version).
- [ ] Complete report-level attribute extraction and quality review.
- [ ] Complete slide-level visual evidence verification and RoI annotation.
- [ ] Validate case-specific reasoning chains and release the dataset.

## 🖥️ Interactive Demo

The **HistoTrace Path Explorer** provides an interactive interface for understanding the diagnostic question graphs. Select an organ, explore candidate answers, preview the next question, and inspect the evolving reasoning path. The explorer supports English and Chinese interfaces, dynamic graph highlighting, step-by-step navigation, and JSON export.

**[Launch the Path Explorer](https://zhangye-zoe.github.io/HistoTrace/explorer/)** · [Local Explorer](./explorer/index.html)

The explorer simulates template traversal and is intended for research and educational inspection, not clinical diagnosis.

## 📊 Dataset

The curated cohort comprises **2,671 WSIs** paired with pathology reports derived from [HistGen](https://huggingface.co/datasets/david4real/HistGen), spanning five organs and eight TCGA projects.

| Organ | TCGA Project | Train | Val | Test | Total |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Breast | BRCA | 597 | 90 | 168 | 855 |
| Lung | LUAD, LUSC | 570 | 85 | 152 | 807 |
| Brain | LGG, GBM | 335 | 42 | 83 | 460 |
| Uterus | UCEC, UCS | 290 | 45 | 102 | 437 |
| Esophagus | ESCA | 85 | 9 | 18 | 112 |
| **Total** | **8 Projects** | **1,877** | **271** | **523** | **2,671** |

The construction pipeline proceeds from diagnostic task definition and attribute selection to question graph construction, report-grounded extraction, visual evidence completion, and case-specific CoT generation.

For the complete pipeline, diagnostic attribute inventory, annotation policies, and quality control criteria, please refer to:

👉 [**Dataset Construction Guide**](./data/README.md)

## 🧩 Diagnostic Templates

The current v3.0 templates encode diagnostic questions as directed graphs, where nodes represent observations and edges specify answer-conditioned transitions. Terminal nodes represent provisional morphological diagnoses or insufficient evidence.

| Organ | Nodes | Main Branches | Complete Paths | Template | Diagram |
| :--- | ---: | ---: | ---: | :--- | :--- |
| Breast | 21 | 7 | 16 | [JSON](./templates/breast_template.json) | [SVG](./diagrams/breast.svg) · [PNG](./diagrams/breast.png) |
| Lung | 22 | 6 | 14 | [JSON](./templates/lung_template.json) | [SVG](./diagrams/lung.svg) · [PNG](./diagrams/lung.png) |
| Brain | 19 | 6 | 24 | [JSON](./templates/brain_template.json) | [SVG](./diagrams/brain.svg) · [PNG](./diagrams/brain.png) |
| Uterus | 18 | 6 | 16 | [JSON](./templates/uterus_template.json) | [SVG](./diagrams/uterus.svg) · [PNG](./diagrams/uterus.png) |
| Esophagus | 22 | 6 | 24 | [JSON](./templates/esophagus_template.json) | [SVG](./diagrams/esophagus.svg) · [PNG](./diagrams/esophagus.png) |
| **Total** | **102** | **31** | **94** | [Templates](./templates/) | [Diagrams](./diagrams/) |

Complete paths are theoretical, distinct question-node sequences reaching the diagnostic endpoint; they are not validated case-level trajectories. See [Graph Statistics](./statistics/graph_summary.json) for details.

## 🚀 Quick Start

Clone the repository:

```bash
git clone https://github.com/zhangye-zoe/HistoTrace.git
cd HistoTrace
```

Once the explorer has been added to the repository, open `explorer/index.html` directly in a browser, or serve the project locally using Python:

```bash
python -m http.server 8000
```

Then visit [http://localhost:8000/explorer/](http://localhost:8000/explorer/). The explorer reads the organ-specific JSON templates and does not require a model checkpoint or GPU.

The [template construction script](./build_templates.py) defines the diagnostic graph structures. See the [Dataset Construction Guide](./data/README.md) for the annotation workflow.

## 📖 Citation & Acknowledgments

The HistoTrace manuscript is not yet publicly available. Citation information will be provided upon public release.

We gratefully acknowledge the **HistGen** team for releasing their TCGA-derived WSI–report pairs and the organizers of the **REG² Challenge** for their contributions to structured diagnostic reasoning and pathology report generation.

If you use these resources in your research, please cite their original publications where applicable and comply with their respective access and usage terms.

- **HistGen (MICCAI 2024):** [Paper](https://doi.org/10.1007/978-3-031-72083-3_18) · [Code](https://github.com/dddavid4real/HistGen) · [Dataset](https://huggingface.co/datasets/david4real/HistGen)
- **REG² Challenge:** [Challenge Website](https://reg2026.grand-challenge.org/) · [Data Description](https://reg2026.grand-challenge.org/data-description/) · [Dataset](https://registry.opendata.aws/reg-2026/)

See [Acknowledgments and original references](./data/README.md#4-acknowledgments) for additional details.
