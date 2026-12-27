# RQ4 Limitations — required scientific disclosures

1. **No independent human-annotated ground truth**: Real-world semantic Precision/Recall/F1 are not available.
2. **Controlled fault injection is illustrative**: The synthetic confusion matrix intentionally alters predictions; it is not evidence of natural real-data failure rates.
3. **Technical oracles share a deterministic set-task definition with the model**: Passing tests means consistency with URI set operations, not real-life skill correctness.
4. **Not-evidenced is not absent**: Resume omissions and extraction errors can hide genuine proficiencies.
5. **Partial and unknown inputs**: Unknown evidence suppresses scores, while partial evidence yields provisional observed-set scores only.
6. **Nonrepresentative real diagnostic subset**: Twelve fixed pairs are not an unbiased sample of all possible jobs or resumes.
7. **ESCO URI resolution and alias normalization can be wrong semantically** even when formal URI and exact-label checks pass.
8. **Reference template is unreviewed**; its mere presence does not establish accuracy, agreement, or annotation reliability.
9. **Reviewer role strings are not identity verification**; a future independently adjudicated evaluation still requires procedural evidence.
10. **No impact on V2 ranking**: The RQ4 checks do not validate Recommendation V2's Top-5 ranking scores or weights.
