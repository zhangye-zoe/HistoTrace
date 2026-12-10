# v4.0 structural validation

- 2,671 source records; exact WSI ID uniqueness; 2,671 distinct TCGA patient barcodes; no patient barcode shared across train/validation/test.
- All five organs represented; project/organ checks passed; all 2,671 cases have an ordered candidate route.
- 30 route templates, 258 route-specific observation nodes; globally unique IDs and valid conditional prerequisites.
- Report-evidence offsets validated against source strings; supported answers checked against the categorical vocabulary.
- 2,181 single report-route candidates, 109 conflicting diagnoses, 381 unresolved diagnoses. 1,030 report-candidate observation records (746 train, 83 validation, 201 test).
- 1,713 supported candidate step answers, 19,353 pending visual steps, 3,020 conditional pending steps, 185 inapplicable steps and 162 conflicting report steps.
- Raw annotation preserved; training split files parsed successfully, with unique IDs and no null answers. Explorer embedded templates checked against the canonical JSON.

These are structural and extraction-policy checks, not expert review. Report routing and regex extraction are not validated clinical labels; browser interaction and WSI/ROI verification have not been performed. The generated training files are provisional sparse supervision, not complete CoT trajectories.
