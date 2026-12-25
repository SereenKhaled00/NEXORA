# Course explanation count reconciliation — Section 7 / Table 4.23

Scope: historical operational Option B results underlying the reported 22,669 and 22,687 counts. This is not a new v1.2 operational run or proof of independent semantic accuracy.

## Result
The 22,669 ranked resume–course recommendation records correspond to 22,687 course–skill explanation records because the two outputs use different record granularities. Of the unique resume–course recommendations, 22,651 have one associated ESCO skill and 18 have two distinct associated ESCO skills. Each additional skill produces one explanation record without duplicating the ranked course recommendation. Verification identified no duplicate resume–course keys, duplicate resume–course–skill keys, orphan explanations, or mismatches between explanation ranks and recommendation ranks.

Multi-skill recommendations: Financial Accounting Fundamentals (12, accounting and financial statements); Introduction to Management Consulting (6, management consulting and advise others). All 18 involve distinct resumes.

## Evidence provenance
The newly received Task5 archive has an empty operational output directory. Rather than substitute legacy results, the three files were regenerated using the original course adapter (`01_FINAL_CODE.zip`), saved operational skill-gap table, native candidate skills, accepted job skills, historical 411-key exclusion register and ESCO metadata (`02_FINAL_DATA (2).zip`), approved course mappings (`Task5_Course_Recommendations.zip`), and the original prepared catalog. The catalog was recovered from a complete local ZIP member in the truncated `Nexora_Salma_DATA.zip`, with CRC and original SHA-256 matching. The operational skill-gap table and catalog matched the supplied original `Manifests.zip` entries. Recomputed counts matched all evaluable pair classifications. All three reproduced CSVs match the supplied original manifest byte-for-byte. No original upload was changed. The full upstream workflow was not rerun; this is targeted reconstruction and reconciliation.

## Run
`python verify_course_explanations.py` (Python standard library only). The verifier checks the three reconstructed file hashes, record cardinalities, key integrity, rank equality, approved mapping and actionable priority membership, and covered skill sets. `multi_skill_recommendations_18.csv` and `multi_skill_explanation_details_36.csv` provide exact affected records. `verification_summary.json` and `original_manifest_comparison.csv` record the findings.

## Suggested report text (historical counts)
The 22,669 ranked resume–course recommendation records correspond to 22,687 course–skill explanation records because the two outputs use different record granularities. Of the unique resume–course recommendations, 22,651 have one associated ESCO skill and 18 have two distinct associated ESCO skills. Each additional skill produces one explanation record without duplicating the ranked course recommendation. Verification identified no duplicate resume–course keys, duplicate resume–course–skill keys, orphan explanations, or mismatches between explanation ranks and recommendation ranks.

Recompute the counts after final corrected v1.2 outputs are adopted; retain this evidence as a historical audit. Share within authorized project team only (resume identifiers).
