# RQ2 evaluation: read this first

**How the labels were made.** The RQ2 reference labels and the second labels were prepared with AI assistance. They were not independently verified by humans. The scores therefore measure agreement with AI-assisted reference labels, not accuracy against human ground truth.

**File names.** Some original file names, scripts and protocol documents contain the words "HUMAN ANNOTATION", "annotator" or "human reviewers". They were kept because the scripts and hashes use them. They describe the original plan or the original file name and are not evidence of human verification.

| Folder or file | Content |
|---|---|
| `protocol/` | Guidelines, protocol v2.1 and approvals |
| `scripts_v1_0/`, `results_v1_0/` | Evaluation of the original parser |
| `scripts_v1_2_and_aud04/`, `results_v1_2/` | Evaluation of the corrected parser (main results) |
| `aud04_no_adjudication/` | Earlier AUD-04 stage: agreed-only results and F1 bounds. Statements such as "not resolved" describe that stage |
| `aud04_automated_adjudication/` | **Current AUD-04 result:** automated, AI-assisted adjudication of the 36 double-labeled resumes. No human adjudication took place |
| `RQ2_NEW_AND_OLD_RESULTS.csv` | All results side by side |

The main skills result is F1 = 0.400. With the automated adjudication it is 0.407 on the 120 resumes and 0.511 on the 36.
