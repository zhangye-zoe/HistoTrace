# Source CoT comparison

Independent viewers under `explorer/comparison/`. No existing v5/v6 files, templates, or training data are changed.

## Source extraction

- HistoTrace: `spdr_2671_cot_qa_chain_v3.json` — 2,671 cases, five organs, 27,565 Q/A records, 13,863 literal NaN answers. Source is report-derived and not WSI-pixel-verified.
- REG²: `train_CoT_v01(20261027-091555)(2).json` — 11,220 cases, seven organs. The file has no scale metadata.

Question text is the node key within an organ, preserving exact spelling and wording. Every nonempty next_question is an explicit directed edge, grouped by source and target with all exact nonterminal answer values and occurrence counts. Blank next_question contributes to the node's terminal count. Target-only question nodes are retained, not repaired. Same question/answer may point to multiple destinations. A cycle in the aggregate can reflect revisiting a different lesion, and a graph path is not necessarily an actual patient trace. No question, answer, or scale is inferred from clinical knowledge.

The compressed JSON files contain aggregated graph statistics, no source IDs or complete final report bodies. In each graph, nodes are [question, scale, occurrence_count, terminal_count]; edges are [source_index, target_index, occurrence_count, distinct_answer_count, [[answer, count], ...]]; dx entries are [recorded diagnosis, case_count, indices of all question edges in matching cases]. For HistoTrace, diagnosis uses structured_report.histological_type (excluding literal NaN); REG² uses exact answers to numbered diagnosis questions, allowing multiple diagnoses per case. Diagnosis highlighting is the union of question edges, not a sequence or answer-level diagnosis-conditioned rule. Counts on edges are whole-organ counts. The viewer validates counts and exports uncompressed JSON for each selected organ. The graph layout is a presentation algorithm; it does not change source edges.

Both pages are separate from the proposed shared-evidence graph. No source case records are copied into the repository. No clinical validation is implied.
