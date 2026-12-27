# AUD-09 — Experimental Design Update

**Target section:** 3.10 — Experimental Design

**Placement:** After the existing RQ3 experimental design paragraph and before RQ4.

**Update type:** Supplementary addition. Retain the existing experimental design and automated diagnostic methodology.

---

## Supplementary Contextual Semantic Evaluation

The frozen sample of 200 raw skill-phrase occurrences from 186 resumes across 24 categories was used for a supplementary rubric-guided AI-assisted contextual semantic evaluation. The sampling procedure retained phrase occurrences before normalization-specific filtering and deduplication, using a fixed random seed of 42.

The evaluation considered the original skill expressions, available resume context, and corresponding ESCO candidate concepts. A predefined evaluation rubric distinguished skill validity, accepted mapping correctness, ambiguous candidate support, and reasons for unmapped expressions.

Three evaluation versions were compared, with Version B serving as the AI-assisted baseline. Rather than relying solely on majority voting, disagreements were examined using available ESCO concept definitions and contextual evidence. The final decisions were consolidated into an adjudicated evaluation dataset with documented decision sources, correction logs, and structural and logical validation checks.

Agreement across evaluation versions was interpreted as inter-version agreement rather than independent human inter-annotator agreement. The evaluation was conducted as a supplementary assessment without modifying the operational normalization procedure, original mapping decisions, or downstream recommendation outputs. Its findings represent AI-assisted semantic estimates rather than independently verified human ground truth.