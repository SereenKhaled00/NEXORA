# RQ2 conditional approval — requested policy clarifications

To: Sereen (NEXORA Project Lead)  
From: Maymona (Resume Processing / RQ2 Evaluation)  
Protocol revision: **2026-11-20-RQ2-v2**  
**Requested status:** Please approve this revised policy **before** sending the prepared, blinded reviewer kits to Layan and Salma. The 120/36 distribution itself was previously conditionally approved. The new reviewer packages have not been sent by this file preparation step.

## 1. Skills: accepted ESCO standardized skills, not raw mentions

The frozen model column `pred_skills` was generated from `canonical_skill` in the existing automatically accepted `resume_esco_skills.csv` and not directly from `resume_skills_raw.csv`. There are **464 distinct predicted skill labels** across 120 sampled resumes; every one was found in the 13,939-row preferred-label reference included with the reviewer kits. Consequently the primary skill metric will be called **ESCO-standardized skill identification (accepted mapping output) — strict canonical-label micro Precision / Recall / F1**, not raw skill mention extraction accuracy.

Human reviewers inspect source PDFs independently and enter ESCO preferred labels as `gt_skills` when unambiguously justified. To normalize clear synonyms, use the supplied **ESCO alias reference** and concept description, but never accept an ambiguous alias without evidence; reviewers may mark unresolved cases as ambiguous. Both predictions and GT are scored using strict preferred-label string identity after Unicode NFKC, casefold, and whitespace collapse. **No fuzzy matching or automatic synonym equivalence at scoring time.** Any raw-skill metric would require a separately specified raw mention GT and is **not claimed** by this protocol.

## 2. Employment date and work record comparison

Primary choice: **STRICT TEXT** (the method implemented by the original RQ2 comparison function). Preserves source partial dates, case-insensitive only; `06/2011` vs `June 2011`, or `Present` vs `Current`, are **different** for primary scoring, and this limitation will be reported. Missing start/end is not invented. In date-item GT, only explicitly existing start/end text is included. In whole employment records, missing pieces are retained as empty positions (`Title#Start#` or `Title##End`). Each record is **title + start + end**; entire three-part triplet must match for record-level true positive. The separate titles/dates metrics show partial extraction correctly. A later calendar-equivalence metric (if ever adopted) requires new, predeclared evaluation specification and must be reported separately; it is not part of RQ2 v2 primary results.

## 3. Missing and non-judgeable fields

Every `gt_*` now has a companion `status_*` column (see `ANNOTATION_GUIDELINES_v2.md`):

- `NOT_REVIEWED`: blank GT, incomplete (never scored as absent).
- `PRESENT`: observed source evidence and definite label(s), scored.
- `ABSENT`: reviewed and no evidence. GT `__NONE__` for list/education, `false` for summary, scored (possible system FP, not a fabricated TP).
- `AMBIGUOUS` and `UNREADABLE`: blank GT, reviewer note required, **excluded for that specific field** and counted transparently.
- `UNKNOWN_EDUCATION`: education is described but attained level not identifiable; `gt_education_level=unknown`, note required, **excluded from education metrics**. Unlike missing education (`ABSENT`), it is not a true negative; system `unknown` is no degree prediction, never a true positive.

Even if one field is unjudgeable, other judgeable fields can be scored independently. Overall `annotation_status=completed` requires that all six fields have been reviewed (not necessarily judgeable). `summary_present` is evaluated as **presence detection** (`true` positive, `false` negative), counting `false`/`false` as a true negative. For precision/recall/F1 zero denominators are reported `N/A`, not zero.

The new **evaluation-only** `rq2_evaluate_v2.py` implements these distinctions and refuses to report metrics unless all 120 final GT rows have `adjudication_status=finalized` and satisfy field rules. No extraction notebook or frozen prediction output has been modified.

## 4. Frozen source, outputs, and distribution

- `ORIGINAL_FREEZE_VERIFIED_v2.json` contains SHA-256 of **the original 203 MB archive itself**, all **nine original extraction/processing notebooks**, original runner/dependency files, original processed source/output CSVs including `resume_jobs.csv`, ESCO references, and the 120-row frozen prediction snapshot, all independently re-verified from the source archive.
- The frozen prediction CSV in the **Maymona-coordinator-only** package has unchanged SHA-256: `4655ad92a41cfa4b846a3d2618171a385a591aa5323f0997c801214d6af489da`. This is a **derived evaluation projection** from originally frozen outputs; it is **not** a fresh notebook rerun or an independent extraction software version.
- **Correction to the prior `APPROVAL_NOTE`:** The **Sereen approval packet does NOT include prediction values**; it includes **only the hash identifying the private frozen prediction snapshot**. That prediction file exists **only in Maymona's coordinator-only package**. The two reviewer packages also contain **no predictions**, no assignment-category list, no other person's answers.
- Layan ZIP = 60 primary + 18 secondary + their 78 original PDF files + reference taxonomy + the new guideline. Salma ZIP is the same distribution for her assigned 78 resumes. PDF bytes were matched to the original source and previously assigned PDF checksums; there is no new source dataset.

## Explicit request

Please confirm approval for **(a)** the ESCO standardized skills metric and canonical-label policy, **(b)** strict-text dates and whole-triplet employment comparison, **(c)** field status/exclusions/unknown education conventions, **(d)** original freeze and isolated reviewer packages. Then Maymona can send **only each person's ZIP** and begin independent Human Annotation. No scientific Precision/Recall/F1 is claimed yet.

**Privacy:** Sereen's approval ZIP contains no PDFs and no predictions; keep sample assignments private to the team. Reviewer PDFs contain CV personal information and must be shared in restricted internal storage only.
