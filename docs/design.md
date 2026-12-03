# Design notes

The submitted HistoTrace supplement, section A.1, Tables S1–S2, defines organ-specific question graphs and answer-dependent transitions. Figure S2 reports 29 existing diagnostic tasks. This revision extends that research design; it does not claim that all newly proposed attributes were annotated in the submitted dataset.

| Organ | Early morphology | Later hypothesis | Characterization |
|---|---|---|---|
| Breast | Glands, discohesive single-file growth, duct confinement and stromal invasion | Invasive ductal/lobular or DCIS, other/uncertain | Nottingham components before grade, in situ nuclear grade where applicable, vascular invasion |
| Lung | Glandular vs squamoid vs ambiguous architecture, glands, mucin, keratin and bridges | Adenocarcinoma/SCC or other/uncertain | Architectural patterns, mitoses, necrosis and invasion |
| Brain | Infiltration, round nuclei, branching vessels, cellularity, atypia, necrosis, microvascular proliferation, mitoses | Morphological glial hypothesis, not integrated WHO classification | Ancillary review and explicitly documented WHO grade |
| Uterus | Glands, solid fraction, papillae, biphasic architecture, mesenchymal elements, atypia and mitoses | Endometrioid/serous/carcinosarcoma or other/uncertain | Histologic grade for applicable endometrioid carcinoma, myometrial and lymphovascular invasion |
| Esophagus | Glandular vs squamoid vs ambiguous architecture, glands, mucin, keratin and bridges | Adenocarcinoma/SCC or other/uncertain | Barrett-associated dysplasia when applicable, differentiation and invasion layer, lymphovascular/perineural invasion |

References for clinical background (not proof of the proposed DAGs):
- IASLC/ATS/ERS international multidisciplinary classification of lung adenocarcinoma: https://pmc.ncbi.nlm.nih.gov/articles/PMC4513953/
- ICCR invasive breast carcinoma reporting recommendations: https://doi.org/10.1111/his.15191

All five graphs should receive organ-specific pathologist review before scientific release. In particular, distinguish tissue coverage from absence, explicit negative evidence from missing evidence, morphology from diagnostic labels, grade from stage, and historical from modern integrated molecular classifications. A skipped node means not visited, not negative. A morphology review node is not a claim of an additional observed RoI unless separately annotated.

## Graph semantics

Each transition maps an answer (or `default`/`unknown`) to a single successor node ID. `next_question` is a derived map of the same keys to successor question text. The DAG is acyclic and ends at `diagnosis_synthesis`. `null` is missing evidence. `Indeterminate` is an explicit uncertain finding. An unresolved branching answer may follow a fallback edge for planning only, with a provisional mask that propagates downstream. Never treat the fallback as a ground-truth route. The topology is intentionally finite and does not encode unrestricted clinical reasoning or all combinations of observations.

## Training safeguards

Use reviewed evidence and confirmed visual observations as labels according to their provenance. `next_question_supervision` is a conservative structural mask, not clinical certification. Do not use report-derived labels as proof of the corresponding pixels. The current pipeline does not assign RoI or magnification ground truth; those require visual annotation. Keep patient splits unchanged, and derive or revise graphs without using held-out label distributions to optimize test performance.
