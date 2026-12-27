# RQ2 Annotation Protocol — Amendment v2.1 (2026-11-22)

**Reason.** Protocol v2 planned a final adjudication of the disagreements between the two annotators on the 36 double-reviewed resumes. The team decided not to add any further human review, and the coordinator (team lead) did not accept the primary labels as an *adjudicated* ground truth, because exact agreement on skills is low (25%). This amendment replaces the adjudication step with a documented alternative.

**What changes**
1. The reference is named **Primary-Annotated Reference** (not "adjudicated ground truth"). For each of the 120 resumes it is the label set of its primary annotator (Layan for 60 resumes, Salma for 60), unchanged.
2. No adjudication was performed. The 36 second reviews are used for inter-annotator agreement and for a sensitivity analysis; they never change the reference.
3. The disagreements are disclosed: 56 field values listed, of which 53 are real disagreements and 3 are fields that both annotators marked as unjudgeable. Excluded (unjudgeable) fields are reported per field.
4. Two additional analyses: (a) metrics on the 36 double-reviewed resumes with each annotator as the reference; (b) metrics on the agreed-only subset (field values on which both annotators agree).
5. Reporting: results are labelled "against the Primary-Annotated Reference"; the low skills agreement and the limits of a single-annotator reference are stated in Chapter 4.

**What does not change**: the extraction code, the frozen system predictions (SHA-256 `4655ad92…89da`, verified before every run), the 120-resume sample, the six fields, the status codes and exclusion rules, and the strict matching rules (`rq2_shared_v2.py`).

**Timing (stated for transparency).** The primary-annotator rule was proposed to the coordinator on 22 Nov 2026 before any RQ2 metric had been computed. A first computation with exactly this rule was then run during preparation; neither the rule nor any matching setting was changed after it. This amendment records the rule and the naming requested by the coordinator.

**Files**: `scripts/build_primary_annotated_reference.py` (builds the reference), `scripts/rq2_evaluate_v2_1.py` (same scoring as v2; accepts the Primary-Annotated Reference status and labels the output accordingly), results in `results/primary_annotated_reference/`.

**Provenance of the labels.** Salma's final files have the same gt_* and status_* values (0 changed cells of 78 resumes) as her earlier files marked "SOURCE-BASED PROPOSAL, NOT HUMAN-VERIFIED"; only notes and annotation_status changed. Layan's and Salma's independent review is recorded as their declaration. The files do not establish human verification, so the reference must not be described as verified human ground truth.
