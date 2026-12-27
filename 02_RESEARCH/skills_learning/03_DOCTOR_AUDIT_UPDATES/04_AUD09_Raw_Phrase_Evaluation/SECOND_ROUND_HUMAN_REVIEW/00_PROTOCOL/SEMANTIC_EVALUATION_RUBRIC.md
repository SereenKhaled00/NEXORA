# NEXORA AUD-09: Contextual Semantic Evaluation Rubric

## 1. Evaluation scope

Evaluate the frozen sample of 200 raw phrase occurrences.
No sampled occurrence may be removed or replaced.

Assess each phrase using its original source line, relevant
skills-section context, and the supplied ESCO concept reference
where applicable.

The evaluation concerns contextual semantic correctness,
not lexical similarity alone.

## 2. Skill validity

YES: The phrase expresses a meaningful skill or relevant
knowledge in context.

NO: The phrase does not express a skill or relevant knowledge.

UNCERTAIN: Available context is insufficient to determine
whether the phrase expresses a skill.

## 3. Accepted mapping correctness

Evaluate Accepted records only.

YES: The ESCO concept matches the intended meaning and
appropriate level of granularity.

NO: The concept has an incorrect meaning, inappropriate
granularity, or is assigned to a non-skill phrase.

UNCERTAIN: Context or concept information is insufficient.

For other mapping statuses, record NA.

## 4. Ambiguous candidate support

Evaluate Ambiguous records only.

YES: At least one supplied ESCO candidate is contextually
supported. Record the supported candidate URI(s).

NO: None of the supplied candidates is contextually supported.

UNCERTAIN: Evidence is insufficient.

For other mapping statuses, record NA.

## 5. Unmapped reason

Evaluate Unmapped records only.

NON_SKILL: A meaningful expression that is not a skill.

VALID_SKILL_NO_EXACT_ALIAS: A valid skill expression that
received no accepted exact-alias mapping.

FRAGMENT_OR_NOISE: An incomplete, malformed, or noisy expression.

UNCERTAIN: Available evidence is insufficient.

OTHER: Another documented reason.

For other mapping statuses, record NA.

An unmapped expression must not be interpreted as proof
that no corresponding ESCO concept exists.

## 6. Error documentation

Use the notes field to document the justification for
each decision, particularly incorrect or uncertain cases.

Suggested error tags:

WRONG_SENSE
WRONG_GRANULARITY
NON_SKILL
FRAGMENT_OR_NOISE
VALID_SKILL_NO_EXACT_ALIAS
INSUFFICIENT_CONTEXT
MULTIPLE_SUPPORTED
OTHER

## 7. Independent review

Reviewers must complete their own evaluations without
consulting one another's decisions.

Preserve both original completed reviewer files.

Resolve disagreements after independent review and
document adjudication decisions and unresolved cases.

Disclose any AI assistance. AI-generated decisions must
not be represented as independent human judgments.

## 8. Evaluation measures

Report accepted mapping coverage using all 200 occurrences.

Report semantic precision separately using Accepted records
with definitive adjudicated decisions.

If uncertainty remains, report the number of unresolved
records, the evaluated denominator, and precision bounds.

Report ambiguous candidate support and unmapped error
categories separately.

Coverage must not be interpreted as semantic accuracy.

## 9. Data protection

Keep resume-derived content within the authorized
project team and use only the necessary context.

Do not disclose unnecessary personal information.

## 10. Operational preservation

This evaluation does not automatically modify approved
ESCO mappings, research algorithms, or operational outputs.
