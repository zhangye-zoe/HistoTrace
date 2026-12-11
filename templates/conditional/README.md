# PathSCAN Conditional Graph · 1.0

A minimal, report-derived reorganization of the original PathSCAN CoT, inspired by REG². It is a different research configuration from the image-first v5/v6 proposals. No previous source files or generated data are overwritten.

- 5 organs, 18 distinct **task sequences** (3/3/3/4/5), 55 unique organ-specific task IDs, 78 routing nodes. A routing node can duplicate a task ID to encode prior answers; the model's existing task head is shared.
- All task IDs, magnifications and answer labels come from the supplied `spdr_2671_cot_qa_chain_v3.json`. Equivalent source question variants are normalized to a common original wording, with the original text retained in `source_question`. The source is report-derived, not WSI-verified.
- Answer-conditioned transitions use only the current graph state and current answer, never TCGA project, ground-truth report or route ID at inference. NaN/unseen values take a fallback; NaN is not a negative finding or a clinical class.
- Breast/Brain paths change observation priority only; Lung/Uterus/Esophagus include different visited attributes. This is a proposed graph, not an expert-validated differential-diagnosis protocol. Histology can be decided early, so this does not establish autonomous differential diagnosis.
- The Uterus grade question preserves historic report supervision where retained, not a recommendation that FIGO grading applies to all histologies. Brain historical WHO grade is not an integrated molecular diagnosis. Esophagus keratinization has zero known answer labels in the source.

## Files

- [Graph specification](graph_spec.json) — conditions, exact original answer vocabulary, scale and question aliases.
- [Compiled graph](graphs.json) — deterministic answer-labelled DAG, shared suffix nodes, complete path sequences.
- [Validation summary](../../statistics/conditional_validation.json) — actual results from migration of the supplied 2,671-record JSON.
- [Interactive explorer](https://zhangye-zoe.com/HistoTrace/explorer/conditional/) — five organs, route highlighting, next-question simulation.
- [Builder](../../build_conditional.mjs) — Node 18+; writes new files exclusively.

## Reproduce

```bash
node build_conditional.mjs /path/to/spdr_2671_cot_qa_chain_v3.json data/conditional/generated
```

The input must be the original CoT array, not the repository's raw `data/original_anotation.json` (which is WSI–report pairs and lacks these original QA answers). The exact full migrated dataset is distributed separately to the project owner; it is not embedded in this public commit. The script creates the complete JSON plus train/val/test files and a detailed validation report without altering the input. Use a fresh output directory; existing files are never overwritten.

## Supervision and data integrity

13702 nonmissing source answers (including context and synthesis), 13699 retained in the main path, three retained separately in `auxiliary_attribute_supervision` (two uterine FIGO grades and one sarcomatous-component answer). Auxiliary records are not graph edges and are not part of main-chain loss unless separately consumed by the training code. 93 new traversal slots have no source answer and are masked; 169 missing old slots are skipped. 2666 question instances use normalized wording. `answer_supervised` marks source-label availability only, not verified image evidence. `next_question_supervised` is conservatively false after a missing routing answer. 2042 cases have nonmissing labels at all routing gates; 629 do not. All 18 sequences are reached in the source migration, but some are fallback paths with zero fully labelled gates. No label is inferred or changed.

Train/val/test remain 1877/271/523 from the supplied source. Audit source and target by WSI ID/task ID; never use `route_id`, `project`, `structured_report`, source-question aliases or ground-truth answers as inference features. Use predicted answers during autonomous inference; teacher forcing/oracle evaluation must be explicitly labelled. Do not claim actual ROI validation: the supplied CoT contains no ROI coordinates.
