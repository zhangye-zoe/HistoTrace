# HistoTrace: Morphology-Guided Diagnostic Reasoning

HistoTrace is a structured pathology reasoning dataset designed to support evidence-grounded, multi-scale diagnostic reasoning in whole-slide images (WSIs). It constructs organ-specific chains of thought (CoTs) through conditional diagnostic question graphs, progressing from morphological observations to diagnostic conclusions.

## 1. Dataset Overview

HistoTrace comprises **2,671 H&E-stained WSIs** paired with pathology reports across five organs and eight TCGA projects. Samples are organized according to their TCGA project identifiers and mapped to the corresponding organs using a curated manifest.

### Dataset Distribution

| Organ | TCGA Project | Train | Val | Test | Total |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Breast | BRCA (855) | 597 | 90 | 168 | 855 |
| Lung | LUAD (406), LUSC (401) | 570 | 85 | 152 | 807 |
| Brain | LGG (330), GBM (130) | 335 | 42 | 83 | 460 |
| Uterus | UCEC (400), UCS (37) | 290 | 45 | 102 | 437 |
| Esophagus | ESCA (112) | 85 | 9 | 18 | 112 |
| **Total** | **8 Projects** | **1,877** | **271** | **523** | **2,671** |

All WSIs are uniquely identified and matched to their corresponding pathology reports using exact WSI identifiers, with no duplicate records or project–organ inconsistencies.

## 2. CoT Construction Pipeline

The HistoTrace construction pipeline follows an evidence-first paradigm, in which diagnostic conclusions are derived from accumulated morphological evidence rather than predefined disease labels. The pipeline consists of six sequential steps, from organ-specific diagnostic task definition to case-specific CoT generation.

### Step 1. Diagnostic Task Definition

Identify organ-specific diagnostic tasks by analyzing the original pathology reports and summarizing clinically relevant diagnostic objectives, including histological classification, morphological characterization, tumor grading, and invasion assessment.

| Organ | TCGA Project | WSIs | Diagnostic Tasks |
| :--- | :--- | ---: | :--- |
| Breast | BRCA | 855 | Histological subtype classification; stromal invasion assessment; in situ component identification; Nottingham grading; lymphovascular invasion assessment |
| Lung | LUAD, LUSC | 807 | Histological subtype classification; growth pattern classification; squamous differentiation assessment; tumor differentiation assessment; pleural and vascular invasion assessment |
| Brain | LGG, GBM | 460 | Morphological tumor classification; cellular atypia assessment; high-grade morphological feature identification; proliferative activity assessment |
| Uterus | UCEC, UCS | 437 | Histological subtype classification; myometrial invasion assessment; glandular architecture characterization; sarcomatous component identification; applicable histological grading |
| Esophagus | ESCA | 112 | Histological subtype classification; invasion depth assessment; Barrett-associated morphology identification; tumor differentiation assessment; perineural and lymphovascular invasion assessment |

These diagnostic tasks establish the objectives of the subsequent reasoning process without directly exposing the final diagnosis at the beginning of a diagnostic path.

### Step 2. Diagnostic Attribute Selection

For each diagnostic task, identify the morphological attributes required to support its diagnostic conclusion. Candidate attributes are selected according to three criteria:

- **H&E observability:** the attribute must be assessable from H&E images under appropriate observation and sampling conditions.
- **Report traceability:** the attribute should have identifiable supporting evidence in the original pathology reports.
- **Categorical predictability:** the attribute must support a well-defined and clinically meaningful answer space.

Each attribute is further associated with a primary observation magnification, ranging from tissue-level architecture to cellular-level morphology.

| Organ | 5× — Tissue Architecture | 10× — Structural Morphology | 20× — Local Morphology | 40× — Cellular Morphology |
| :--- | :--- | :--- | :--- | :--- |
| Breast | Tumor architecture | Stromal invasion, DCIS, tubule formation | Nuclear pleomorphism, lymphovascular invasion | Mitotic activity |
| Lung | Tumor architecture, pleural invasion | Growth pattern, glandular formation | Keratinization, vascular invasion, nuclear atypia, necrosis | Mitotic activity |
| Brain | Tumor architecture | Infiltrative growth, necrosis | Hypercellularity, microvascular proliferation | Nuclear atypia, mitotic activity |
| Uterus | Tumor architecture, myometrial invasion | Glandular growth, sarcomatous component | Heterologous elements, lymphovascular invasion | Nuclear atypia, mitotic activity |
| Esophagus | Tumor architecture, invasion depth | Barrett-associated morphology, glandular formation | Keratinization, perineural invasion, lymphovascular invasion | Nuclear atypia |

The assigned magnifications indicate preferred observation scales rather than strict constraints. Composite diagnostic outcomes, such as histological subtype and tumor grade, are determined through the integration of multiple morphological attributes.

### Step 3. Diagnostic Question Graph Construction

Construct organ-specific directed diagnostic graphs, in which each observation node represents a diagnostic attribute, each edge defines an answer-conditioned transition, and terminal nodes represent diagnostic conclusions.

Each diagnostic node contains:

- **Diagnostic attribute:** the morphological feature to be assessed.
- **Question:** a concise and clinically meaningful diagnostic question.
- **Answer space:** a predefined set of categorical answers.
- **Magnification:** the preferred visual observation scale.
- **Next question:** the subsequent question determined by the current answer.

An example of a breast diagnostic node is shown below.

| Component | Definition |
| :--- | :--- |
| Attribute | Stromal invasion |
| Question | Is stromal invasion present? |
| Answer space | Present / Absent / Indeterminate / Not assessable |
| Magnification | 10×–20× |
| Next question (Present) | What is the predominant invasive growth pattern? |
| Next question (Absent) | Is an in situ epithelial lesion present? |
| Next question (Indeterminate) | Can the tumor–stroma interface be further assessed? |
| Next question (Not assessable) | Retrieve an alternative region or terminate the branch. |

Each diagnostic path progressively accumulates morphological evidence before reaching an evidence-supported diagnostic conclusion.

The organ-specific diagnostic templates are available in the [templates](./templates/) directory.

| Organ | Diagnostic Template |
| :--- | :--- |
| Breast | [breast_template.json](./templates/breast_template.json) |
| Lung | [lung_template.json](./templates/lung_template.json) |
| Brain | [brain_template.json](./templates/brain_template.json) |
| Uterus | [uterus_template.json](./templates/uterus_template.json) |
| Esophagus | [esophagus_template.json](./templates/esophagus_template.json) |

### Step 4. Report-grounded Attribute Extraction

Extract case-specific attribute values from the original pathology reports according to the predefined diagnostic templates.

Each extracted value is normalized into its corresponding categorical answer space and associated with explicit textual evidence. Existing annotations are cross-checked against the original reports to identify missing, ambiguous, or unsupported labels.

| Attribute Status | Description | Processing Strategy |
| :--- | :--- | :--- |
| Explicitly reported | The report provides a clear attribute value. | Extract and normalize the value. |
| Not reported | No relevant attribute value is provided. | Preserve as missing. |
| Ambiguous | The report provides uncertain or conflicting evidence. | Mark for further verification. |
| Not applicable | The attribute is irrelevant to the diagnostic context. | Exclude the corresponding branch. |

Missing attributes are not inferred from the final diagnosis, and report-derived findings are treated as candidate supervision until their correspondence with the WSI is verified.

### Step 5. Visual Evidence Completion

Retrieve relevant regions of interest (RoIs) from multi-scale H&E WSIs according to the morphological attributes and their associated observation magnifications.

Visual evidence completion serves two purposes:

- **Attribute verification:** verify report-derived attribute values against corresponding morphological evidence.
- **Attribute completion:** identify visual evidence for attributes that are missing or insufficiently described in the pathology report.

Each verified attribute is associated with its categorical value, supporting RoI, observation magnification, and annotation source.

Attributes that cannot be reliably assessed from the available image regions remain unresolved. Molecular and immunohistochemical findings are excluded from H&E-only supervision.

### Step 6. Case-specific CoT Generation

Instantiate the organ-specific diagnostic graphs using verified case-specific attribute values and dynamically traverse the graphs through answer-conditioned transitions.

Each reasoning step is represented as a structured triplet:

**Question → Answer → Next Question**

The diagnostic trajectory terminates when sufficient morphological evidence has been accumulated to support a diagnostic conclusion or when further assessment is not possible.

The resulting CoTs provide variable-length, case-specific diagnostic trajectories characterized by structured categorical answers, multi-scale visual evidence, and evidence-supported diagnostic conclusions.


## 3. Quality Control

Diagnostic attributes are evaluated according to their H&E observability, report-level evidence, and categorical consistency. Report-derived labels and visually verified observations are distinguished explicitly. Missing information is preserved as unknown rather than interpreted as a negative finding.

Attributes requiring immunohistochemical or molecular evidence are excluded from H&E-only diagnostic supervision.

The construction pipeline is designed to ensure structured, traceable, and morphologically grounded diagnostic reasoning.