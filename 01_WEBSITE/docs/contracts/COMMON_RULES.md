# NEXORA — Common Data Contract Rules

## 1. Purpose

Define consistent data exchange rules across all NEXORA modules without changing the approved research methodology.

## 2. Contract Status

- Status: Draft

- Final field definitions require verification against actual module interfaces.

- No module-specific assumptions shall be treated as confirmed requirements.

## 3. Identifier Rules

- All identifiers must be represented as strings.

- Identifiers must preserve their original values.

- Resume, job, course, ESCO, and ONET identifiers must remain traceable.

- Missing identifiers must not be fabricated.

## 4. Missing Values

- Missing or unavailable values must be represented as null where permitted.

- Missing values must not be automatically converted to zero.

- Empty collections represent confirmed absence, not unavailable evidence.

- Unavailable information must be displayed as Not available.

## 5. Input Modes

The application supports two distinct input modes:

- Demo Mode

- External Resume Mode

External resumes must never receive precomputed results belonging to another resume.

## 6. Data Consistency

- All integrated modules must use the same approved data snapshot.

- Recommendation ranks and scores must remain unchanged across modules.

- Direct recommendations and exploratory opportunities must remain distinct.

- Duplicate records must be checked according to the relevant contract.

- Referential integrity must be validated.

## 7. Research Integrity

- Approved algorithms and research configurations must be preserved.

- Recommendation scores must not be interpreted as hiring probabilities.

- Skill coverage must remain distinct from recommendation scores.

- Unknown evidence must not be interpreted as zero coverage.

- Unsupported results must not be fabricated.

## 8. Mock Data

- Mock data is permitted for development and testing only.

- Fixtures must be clearly identified as synthetic.

- Mock results must not be used in the final demonstration as actual results.

## 9. Privacy and Security

- Sensitive resume data must not be committed to Git.

- User sessions must remain isolated.

- Sensitive information must not be stored in client-side cookies or application logs.

- Temporary data must be managed securely.

## 10. Validation

- Required fields must be validated.

- Data types and allowed values must be checked.

- Invalid records must produce clear validation errors.

- Contract tests must pass before final integration.

## 11. Contract Ownership

Shared contract rules are maintained by the Platform and Integration Lead.

Module-specific contracts must be verified against the actual interfaces provided by each module owner.
