# HistoTrace v6.0 — shared evidence graph proposal

This is an isolated research design preview, not a replacement for v5 or verified clinical decision support.

- Five organs and the 37 existing provisional endpoint IDs are retained.
- Low-power root describes coarse morphology; every root answer leads to the same shared next observation and leaves every endpoint structurally feasible.
- Conditional answer-dependent detail nodes rejoin shared observations. All paths progress at nondecreasing magnification; diagnosis is considered only at a shared synthesis node.
- Each endpoint has proposed minimum evidence guards, encoded as disjunctions of conjunctions. Unknown/not assessable is never equivalent to absent. Other and indeterminate remain possible.
- H&E cannot establish molecular glioma classes or certain poorly differentiated/mixed types. The endpoint rules require expert review; they are neither necessary in all real cases nor sufficient for clinical diagnosis.
- One traversal concerns a target lesion. Additional findings and coexisting lesions need separate instances linked at slide level. Magnifications are proposed acquisition levels, not fixed diagnostic standards.
- REG² inspiration: shared invasion, architecture, monotony, necrosis, glandular/squamous and neuroendocrine morphology; avoid organ, procedure, diagnosis count and final-report boilerplate. The supplied REG² dataset had 11,220 records, including 2,213 breast and 945 lung. No source records are copied here. Brain, uterus and esophagus are adapted from HistoTrace v5, not from REG².
- The core graph deliberately separates grade/staging and ancillary attributes. Some legacy attributes are not yet mapped. Existing v5 templates, data and splits are unchanged. No generated WSI traces or report evidence migration is claimed.

Files: [Graph JSON](../../templates/v6/graphs.json), [structural validation](../../statistics/v6_validation.json), [interactive explorer](index.html).
