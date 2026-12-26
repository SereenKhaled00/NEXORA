# Sensitivity analysis and agreed-only evaluation (36 double-annotated resumes)

F1 (precision / recall) of the frozen predictions on the 36 double-annotated resumes with three references. Source: REFERENCE_SENSITIVITY_36.csv.

| Field | Primary annotator as reference | Second annotator as reference | Agreed-only (resumes) |
|---|---|---|---|
| skills | 0.529 (0.364 / 0.966) | 0.47 (0.311 / 0.957) | 0.505 (8) |
| education_level | 0.882 (0.909 / 0.857) | 0.882 (0.909 / 0.857) | 0.882 (35) |
| job_titles | 0.95 (0.944 / 0.956) | 0.945 (0.942 / 0.948) | 0.983 (27) |
| dates | 0.938 (0.923 / 0.954) | 0.927 (0.92 / 0.934) | 0.949 (31) |
| employment_records | 0.854 (0.856 / 0.851) | 0.851 (0.862 / 0.84) | 0.852 (27) |
| summary_present | 0.949 (0.903 / 1.0) | 0.984 (0.968 / 1.0) | 1.0 (32) |

Agreed-only = only the field values for which both annotators gave the same status and the same normalized value (unjudgeable fields excluded).
Largest change of F1 when the reference is swapped: 0.06 (skills, summary). On the agreed-only values the structural fields score the same or higher.
