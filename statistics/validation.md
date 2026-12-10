# HistoTrace v5.0 graph validation

## Structural audit

- Five independent organ DAGs, each with one known-organ WSI entry question.
- Every answer maps to an existing next question or terminal; no cycles, unreachable nodes, empty answer vocabularies or dangling edges.
- All 258 source observation IDs map to reachable canonical graph questions. Identical brain routes share observation sequences; conclusion guards distinguish historical morphology categories without assuming report labels.
- All 37 terminal IDs have at least one guard-compatible path. Every guarded diagnosis also retains other/indeterminate alternatives. Highlighting computes feasible transitions using the guards, not report-route membership.
- Conditional dependency chains and mutually exclusive branches are explicit in answer maps. Unknown is not equivalent to absence.
- Source count, ID uniqueness, project/organ compatibility, original splits and exact report evidence offsets are checked by the builder.

## Template audit and limitations

The v4 report-diagnosis-first routes could not start from an unknown diagnosis. Repeated roots are merged, a mixed breast morphology root answer is added, and equivalent brain routes are consolidated. Review guards prevent selecting candidate morphology endpoints when encoded minimum observations are absent or unknown. Organ-specific applicability text is corrected (pleural elastic-layer guidance retained only for pleural invasion). Other and indeterminate endpoints prevent forced classification.

These constraints are deliberately conservative research heuristics, not necessary-and-sufficient disease criteria. Special subtypes, atypical/mixed patterns, sampling limitations, molecular/IHC-dependent entities and alternative diagnoses need expert assessment. The graph does not claim exhaustive real-world differential diagnosis; it covers the defined HistoTrace endpoint vocabulary and all source template observations. H&E-only brain categories must not be equated with integrated WHO CNS5 diagnoses.

Background for expert review: [WHO CNS5 adult diffuse gliomas](https://pmc.ncbi.nlm.nih.gov/articles/PMC10216527/), [standardized breast pathology report](https://pmc.ncbi.nlm.nih.gov/articles/PMC7920867/), [esophageal carcinoma guidelines](https://pmc.ncbi.nlm.nih.gov/articles/PMC12836548/). These references inform limitations, not validation of every encoded guard.

## Report audit

2,671 source cases rebuilt. Seven cases have a nonempty report-supported contiguous prefix (14 transitions); no report-only traversal chooses a terminal. 1,034 auxiliary records retain report-candidate observations. All report evidence remains unverified at the WSI/ROI level.
