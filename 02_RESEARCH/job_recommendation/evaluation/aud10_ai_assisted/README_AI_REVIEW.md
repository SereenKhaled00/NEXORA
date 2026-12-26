# AUD-10 — AI-assisted semantic review of 100 original job–ESCO links

**Status: AI-assisted assessment complete for member handoff, based on supervisor acceptance reported by Layan.** No independent human validation was performed. Written approval was not supplied; retain supervisor confirmation with the team. Do not present these estimates as human precision.

## Source and method
The existing sample was retained without replacement, resampling, or modification (100 unique job–ESCO links, 100 distinct jobs; seed 20261211; original population 878,724, before the 84 skill-gap-specific exclusions). Additional cross-component scope documentation is deferred for this handoff and may be consulted if needed. The original evidence/sample manifest are included byte-for-byte. The full archived ESCO dictionary clean_skills.csv was retrieved and its SHA-256 exactly matched the automated AUD-10 reference fingerprint: 0d6375e04dda7c53f5596c1f8da434baebda66aa11e7ef6120b7af710b241d91. All 100 URI/label/type/reuse-level matches and nonempty concept descriptions were checked. The frozen subset contains 73 distinct concepts.

A single AI assistant evaluated each sampled link against its exact ESCO concept description and the original job description, using the matched alias to locate source context and reviewing broader responsibility/qualification text when needed (especially uncertain and unsupported cases). This is not a blind human review. A clearly relevant explicitly required or preferred/alternative qualification, or contextual responsibility, was treated as support. A clearly incorrect sense or non-role mention was not accepted. Where the meaning, specificity or evidence was insufficient, uncertainty was retained. Each evidence excerpt occurs verbatim after whitespace normalization in the original job description. No automated textual-support flag was used as a semantic judgment. This is a targeted contextual evaluation, not a claim that every word of every posting received an independent human reading.

## AI-assisted findings
- SUPPORTED: 69/100
- UNSUPPORTED: 22/100
- UNCERTAIN: 9/100
- Conservative contextual support (all sampled links): 69/100 = 69.00% (nominal 95% Wilson CI 59.37%–77.22%)
- Determinate-only semantic precision estimate: 69/91 = 75.82% (nominal 95% Wilson CI 66.10%–83.46%)
- Uncertainty: 9/100 = 9.00% (nominal 95% Wilson CI 4.81%–16.23%)
- Unsupported: 22/100 = 22.00% (nominal 95% Wilson CI 15.00%–31.07%)

The nominal intervals quantify sampling variability conditional on the AI labels, not the correctness of the AI reviewer or the results of a human review. No recall or human reviewer agreement is available. The 99.994% automated lexical-support rate is a separate metric and cannot be compared as if it measured the same quantity.

## Error categories
- AMBIGUOUS_MEANING_OR_GRANULARITY: 8
- INSUFFICIENT_CONTEXT: 1
- IRRELEVANT_OR_NON_REQUIREMENT: 8
- WRONG_SENSE: 14

## Representative examples
- AUD10-034: the string Salt in Salt Lake City refers to a geographic location, not the configuration management software.
- AUD10-060: networking technologies and Cisco/Arista certifications refer to computer networking, not interpersonal networking.
- AUD10-085: ecology is listed in the founder's biography rather than as a veterinarian requirement.
- AUD10-097: patient-safety duties are supported, but the exact ESCO concept of patient-safety theories is not established by the description alone.
- AUD10-041: although the matched alias appears in an employer statement, the actual duties explicitly require mentorship; the relationship is supported for a different contextual reason.

## Handoff and reproducibility
The original sampling manifest is preserved byte-for-byte as historical provenance; its pending-manual-review status is historical, not the current handoff status. No human review is claimed. The included verify_aud10.py reconstructs the sampled row indices and recomputes counts and Wilson intervals from frozen AI labels. With the original source ZIP supplied, it also checks the source fingerprint and sampled relationship keys. It is a newly written verification utility, not the historical sampling script or a reproduction of AI judgments. No production inputs or outputs were changed. The full research archive remains necessary for reproducing the original pipeline.

## Files
- AUD10_AI_ASSISTED_REVIEW_100.csv: AI judgments, English reasons, categories and exact source excerpts for all sample IDs.
- AUD10_AI_ASSISTED_SUMMARY.json: counts, estimates and nominal Wilson intervals.
- AUD10_sample_evidence.csv, AUD10_sampling_manifest.json: preserved original sample and provenance.
- ESCO_CONCEPT_REFERENCE_SUBSET.csv: the original concept descriptions for the distinct sampled URIs from the fingerprint-matched ESCO dictionary.
- SHA256_MANIFEST.csv: package identity manifest.

- verify_aud10.py: standard-library verification utility; run `python verify_aud10.py` after extraction, optionally with the original source ZIP as its argument.
