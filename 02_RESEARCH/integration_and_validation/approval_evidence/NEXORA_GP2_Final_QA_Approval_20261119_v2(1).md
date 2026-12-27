# NEXORA GP2 — Final Confirmed Mapping | QA & Approval Record

**Release date:** 19 November 2026  
**Decision:** Conservative confirmed release; team-approved manual mappings were independently content-reviewed, with eight held out.  
**Canonical source:** 123,842 unique LinkedIn jobs. Seven external Layan IDs excluded from the canonical universe.

## Release mapping classification

| gp2_mapping_status | Count | Final O*NET-SOC code |
|---|---:|---|
| `accepted_exact` | 12,223 | Populated; deterministic accepted |
| `accepted_manual` | 65 | Populated; team-approved and content-supported |
| `hold_content_review` | 8 | **Blank**; pending content review |
| `pending_uncertain` | 9 | **Blank**; manually uncertain |
| `rejected_manual` | 80 | **Blank**; proposal rejected |
| `proposed_unreviewed` | 4,554 | **Blank**; proposal only |
| `unmatched_unconfirmed` | 106,903 | **Blank**; no accepted mapping |
| **TOTAL** | **123,842** | **12,288 confirmed** |

## Final QA checks

- PASS — Exactly **123,842** rows and unique, nonempty `job_id` values; no duplicates.
- PASS — All **12,288 accepted SOC codes** are nonempty and found among **1,016** unique codes in `occupations_master`.
- PASS — SOC code for each non-accepted row in `gp2_final_onet_soc_code` is empty. Layan suggestions are preserved separately as audit-only values.
- PASS — Existing 12,223 deterministic mappings coincide with earlier accepted register by Job ID and code.
- PASS — 65 accepted-manual mappings are independently supported; do not overlap existing accepted mappings.
- PASS — Eight content-audit HOLD mappings stay nonaccepted; nine uncertain and 80 rejected mappings stay nonaccepted.
- PASS — One Layan mapped extra `job_id=3904950856` is absent from canonical 123,842; other external Layan IDs are not imported.
- PASS — Original input datasets were not modified.

## Held out from confirmed release (8)

| Job ID | Proposed O*NET code |
|---|---|
| `3887891159` | `11-2021.00` |
| `3894866907` | `17-3025.00` |
| `3901945305` | `19-4099.01` |
| `3902751783` | `43-4111.00` |
| `3902757244` | `43-4111.00` |
| `3903815634` | `49-2011.00` |
| `3903843314` | `11-3071.00` |
| `3906224895` | `43-1011.00` |

## Approval boundary and usage rules

- The team approved 73 manual-correct proposals. An independent second-pass description review classified 65 as supported and eight as HOLD. Only the 65 are in the conservative confirmed release.
- `gp2_final_onet_soc_code` **is the only production approved code field**. The `layan_proposed_soc_code_for_audit` field must **never** be treated as approved or as a job suitability/match percentage.
- This is a *mapping acceptance* decision, **not** an evaluation of candidate-to-job suitability.
- Acceptance of the baseline 12,223 follows existing deterministic rules (`exact_unique_match` and `official_exact_match`). It is not a claim that each baseline link was newly manually audited.
- Preserve the original CSV/Notebooks, and retain these generated files alongside version manifest/QA record.

## V1-to-GP2 interpretation (release addendum)

The V1 baseline reported by Layan had 13,759 accepted under a less conservative policy: 12,223 deterministic matches and 1,536 high-confidence ambiguous cases based on similarity thresholds. The older V1 `(4)` notebook was not provided for a direct row-level comparison. This GP2 release **does not** accept those 1,536 automatically: only 65 independently content-supported manual cases are added to the deterministic 12,223, yielding 12,288 confirmed. The 4,554 Layan-only unreviewed proposals are not identical to the V1 1,536 cohort. See `NEXORA_GP2_V1_vs_Final_Release_Decision_Log_20261119.md`.

**Release status semantics:** production acceptance is controlled solely by `gp2_mapping_status` and `gp2_final_onet_soc_code`; old notebook/CSV `mapping_accepted` and `onet_soc_code` describe the historical baseline and must not override the GP2 release. The original 123,842 Job IDs stay unchanged.

## Generated files and checksums

- `NEXORA_GP2_Final_Confirmed_Mapping_20261119.csv` — e16c964b4eb39dcf7626ef8319713148b182f7a91a03fff25fd874263c5115c7 (SHA-256)
- `NEXORA_GP2_Confirmed_Only_12288_20261119.csv` — 76a115c7ef284b806f01625d3a50bac158f23062c15c49c697235faa1146b919 (SHA-256)
- `NEXORA_GP2_Hold_8_And_Manual_Decisions_20261119.csv` — a45e9b5c1dc6d98dd3b228df7f9918230a62a09eabcf50eab0c0219290414eac (SHA-256)

## Primary audit inputs and checksums

- `NEXORA_GP2_Canonical_LinkedIn_ONET_123842_Reconciled_Register.csv` — 6664c17b617e64eede71b8cbb76fecaf16c3ec1644b0bd6a66b6ac831ea39f98 (SHA-256)
- `NEXORA_GP2_Deterministic_Accepted_12223.csv` — 29218f222e7f144790c2190b74eb88c79316c1f94f5f2305aa152a96d1f8c953 (SHA-256)
- `NEXORA_GP2_Layan_Only_Reconciled_Validation_4717.csv` — d593eca23a672f9ae6473c8a07dd089e1c233a482bb9e4c56f7ef0df72a0eb87 (SHA-256)
- `occupations_master(2).csv` — d2f0681110ce0b208607c6307feeb8e5f7266f3f135c25ce9aa716743fc65da7 (SHA-256)
- `NEXORA_GP2_73_Mappings_Independent_Content_Audit.xlsx` — 07dd6893c2567b6d3a23a47137e7c37497aa5bc44733ccc6831271cf059939c7 (SHA-256)

## Source ZIP cross-check and integration guidance

- Independently streamed original source ZIP and confirmed **123,842 unique job IDs**, **12,223 `mapping_accepted=True`**, **111,619 `False`**, and 16 original source columns. SHA-256: `88f09f733a4fac0d4911a79e7b98272199ac54ead3ea12b66e13191a1f77c84a`. The source was not modified.
- This deliverable is a **compact, authoritative occupation mapping register**; it does not duplicate the large LinkedIn job descriptions. To enrich original source records, join this register by `job_id` as a one-to-one merge.
- **IMPORTANT:** The old input columns `mapping_accepted` and `onet_soc_code` are historical. For the GP2 release, read `gp2_mapping_status` and `gp2_final_onet_soc_code`. New accepted-manual rows retain `mapping_accepted=False` in the untouched original.
- The compact register and its source ZIP were verified. This v2 handoff ships the compact register and documentation; it does **not** rely on any older full-original-columns archive.
