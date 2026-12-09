# HistoTrace: Dataset Construction Guide

[← Back to Project Overview](../README.md)

HistoTrace is a pathology reasoning dataset under development for evidence-grounded, multi-scale analysis of hematoxylin and eosin (H&E)-stained whole-slide images (WSIs). It represents diagnostic reasoning as organ-specific, answer-conditioned chains of thought (CoTs), progressing from morphological observations to evidence-supported diagnostic conclusions.

## 1. Dataset Overview

The curated cohort contains **2,671 WSIs** paired with pathology reports across **five organs and eight TCGA projects**. The underlying WSI–report pairs are derived from the [HistGen dataset](https://huggingface.co/datasets/david4real/HistGen), with TCGA project membership established using a curated manifest.

| Organ | TCGA Project (WSIs) | Train | Val | Test | Total |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Breast | BRCA (855) | 597 | 90 | 168 | 855 |
| Lung | LUAD (406), LUSC (401) | 570 | 85 | 152 | 807 |
| Brain | LGG (330), GBM (130) | 335 | 42 | 83 | 460 |
| Uterus | UCEC (400), UCS (37) | 290 | 45 | 102 | 437 |
| Esophagus | ESCA (112) | 85 | 9 | 18 | 112 |
| **Total** | **8 Projects** | **1,877** | **271** | **523** | **2,671** |

All records are matched by exact WSI identifiers, with no duplicate WSI IDs or project–organ inconsistencies in the curated manifest. Report matching establishes record correspondence, not necessarily slide-level visibility of every reported finding.

## 2. CoT Construction Pipeline

The pipeline follows an **evidence-first paradigm**: diagnostic conclusions are reached through accumulated morphological evidence rather than used to infer preceding observations.

```mermaid
flowchart TD
    R[Pathology reports] --> A[1. Diagnostic task definition]
    A --> B[2. Diagnostic attribute selection]
    B --> C[3. Diagnostic question graph construction]
    C --> D[4. Report-grounded attribute extraction]
    R --> D
    D --> E[5. Visual evidence completion]
    W[Multi-scale H&E WSIs] --> E
    E --> F[6. Case-specific CoT generation]
    C --> F
```

### Step 1. Diagnostic Task Definition

Analyze the pathology reports to identify organ-specific diagnostic objectives, including histological classification, morphological characterization, tumor grading, and invasion assessment.

| Organ | Diagnostic Tasks |
| :--- | :--- |
| Breast | Histological subtype classification; stromal invasion; in situ component identification; Nottingham grading; lymphovascular invasion |
| Lung | Histological subtype classification; growth pattern classification; squamous differentiation; tumor differentiation; pleural and vascular invasion |
| Brain | Morphological tumor classification; cellular atypia; high-grade morphological features; proliferative activity |
| Uterus | Histological subtype classification; myometrial invasion; glandular architecture; sarcomatous component identification; applicable histological grading |
| Esophagus | Histological subtype classification; invasion depth; Barrett-associated morphology; tumor differentiation; perineural and lymphovascular invasion |

### Step 2. Diagnostic Attribute Selection

Define the morphological attributes required for each diagnostic task according to three criteria:

- **H&E observability:** assessable from H&E images under appropriate sampling conditions.
- **Report traceability:** supported by identifiable report evidence wherever available; otherwise flagged for visual annotation.
- **Categorical predictability:** represented by a finite, clinically meaningful answer space.

Each attribute is associated with a preferred observation magnification.

| Organ | 5× | 10× | 20× | 40× |
| :--- | :--- | :--- | :--- | :--- |
| Breast | Tumor architecture | Stromal invasion, DCIS, tubule formation | Nuclear pleomorphism, lymphovascular invasion | Mitotic activity |
| Lung | Tumor architecture, pleural invasion | Growth pattern, glandular formation | Keratinization, vascular invasion, nuclear atypia, necrosis | Mitotic activity |
| Brain | Tumor architecture | Infiltrative growth, necrosis | Hypercellularity, microvascular proliferation | Nuclear atypia, mitotic activity |
| Uterus | Tumor architecture, myometrial invasion | Glandular growth, sarcomatous component | Heterologous elements, lymphovascular invasion | Nuclear atypia, mitotic activity |
| Esophagus | Tumor architecture, invasion depth | Barrett-associated morphology, glandular formation | Keratinization, perineural invasion, lymphovascular invasion | Nuclear atypia |

*DCIS: ductal carcinoma in situ. Magnifications are preferred observation scales, not strict constraints. The table summarizes representative attributes; branch-specific extensions are defined in the templates. Histological subtype and applicable grades are composite outcomes, rather than single-scale observations.*

### Step 3. Diagnostic Question Graph Construction

Construct organ-specific directed graphs in which observation nodes represent diagnostic attributes, edges encode answer-conditioned transitions, and terminal nodes provide a provisional morphology-based diagnosis or indicate insufficient evidence.

Each node specifies a question, a categorical answer space, a preferred magnification, and an answer-to-next-node mapping. Branches are selected using observed morphology rather than TCGA project labels or known final diagnoses.

**Diagnostic node example (Breast, B11):**

| Component | Definition |
| :--- | :--- |
| Attribute | Stromal invasion |
| Question | Is stromal invasion visible? |
| Magnification | 10×–20× |
| Answer space | Present / Absent / Indeterminate / Not assessable |
| Next node | Present → B15; Absent → B80; Indeterminate / Not assessable → B98 |

#### Organ-specific Templates and Diagnostic Graphs (v3.0)

| Organ | Nodes | Main branches | Complete paths | Template | Diagnostic graph |
| :--- | ---: | ---: | ---: | :--- | :--- |
| Breast | 21 | 7 | 16 | [JSON](../templates/breast_template.json) | [PNG](../diagrams/breast.png) · [SVG](../diagrams/breast.svg) |
| Lung | 22 | 6 | 14 | [JSON](../templates/lung_template.json) | [PNG](../diagrams/lung.png) · [SVG](../diagrams/lung.svg) |
| Brain | 19 | 6 | 24 | [JSON](../templates/brain_template.json) | [PNG](../diagrams/brain.png) · [SVG](../diagrams/brain.svg) |
| Uterus | 18 | 6 | 16 | [JSON](../templates/uterus_template.json) | [PNG](../diagrams/uterus.png) · [SVG](../diagrams/uterus.svg) |
| Esophagus | 22 | 6 | 24 | [JSON](../templates/esophagus_template.json) | [PNG](../diagrams/esophagus.png) · [SVG](../diagrams/esophagus.svg) |
| **Total** | **102** | **31** | **94** | [Templates](../templates/) | [Diagrams](../diagrams/) |

Complete paths count distinct question-node sequences reaching the diagnostic endpoint, rather than combinations of answer labels. These are theoretical graph paths, not observed case-level frequencies. Insufficient-evidence paths are excluded from this count. See [graph statistics](../statistics/graph_summary.json) for details.

### Step 4. Report-grounded Attribute Extraction

Extract case-specific attribute values from the source pathology reports using the diagnostic templates. Normalize explicit findings into the predefined answer categories and retain the supporting textual evidence.

| Report Status | Processing Strategy |
| :--- | :--- |
| Explicitly reported | Extract the value and retain its source evidence. |
| Not reported | Preserve the value as missing (`null`). |
| Ambiguous | Flag uncertain or conflicting evidence for review. |
| Not applicable | Skip the irrelevant attribute or branch. |

Missing attributes are not inferred from the final diagnosis. Report-derived attributes remain candidate labels until their correspondence with the WSI is verified.

### Step 5. Visual Evidence Completion

Identify relevant multi-scale regions of interest (RoIs) to verify report-derived findings and complete missing morphological observations. Associate verified attributes with their categorical answers, spatial coordinates, magnifications, and annotation sources.

Attributes that cannot be assessed reliably remain unresolved. Missing report evidence and unavailable visual evidence are recorded separately; neither is interpreted as a negative finding.

### Step 6. Case-specific CoT Generation

Instantiate the organ-specific templates with verified attribute values and traverse the graphs using answer-conditioned transitions. Each reasoning step is represented as a structured triplet:

**Question → Answer → Next Question**

A trajectory terminates at an evidence-supported provisional diagnosis or an insufficient-evidence endpoint. This design supports variable-length, case-specific reasoning paths with traceable morphological evidence.

## 3. Quality Control

The construction process evaluates H&E observability, report evidence traceability, categorical consistency, transition validity, and slide-level correspondence. Context-dependent findings require adequate tissue representation. Molecular and immunohistochemical results are excluded from H&E-only supervision, and integrated diagnoses or grades that require ancillary evidence are not asserted from morphology alone.


## 4. Acknowledgments

We gratefully acknowledge the **HistGen** team for releasing their TCGA-derived WSI–report pairs, which serve as the data foundation for HistoTrace. We also thank the organizers of the **REG² Challenge** for their contributions to structured diagnostic reasoning and pathology report generation.

If you use HistoTrace in your research, please also acknowledge the following original resources and cite their associated publications, where applicable.

**- HistGen**

Guo, Z., Ma, J., Xu, Y., Wang, Y., Wang, L., and Chen, H. *HistGen: Histopathology Report Generation via Local-Global Feature Encoding and Cross-modal Context Interaction.* MICCAI, 2024.

[Paper](https://doi.org/10.1007/978-3-031-72083-3_18) · [Code](https://github.com/dddavid4real/HistGen) · [Dataset](https://huggingface.co/datasets/david4real/HistGen)

**- REG² Challenge**

*Pathologist Reasoning-Guided Report Generation Challenge (REG2026).*

[Challenge Website](https://reg2026.grand-challenge.org/) · [Data Description](https://reg2026.grand-challenge.org/data-description/) · [Dataset](https://registry.opendata.aws/reg-2026/)

