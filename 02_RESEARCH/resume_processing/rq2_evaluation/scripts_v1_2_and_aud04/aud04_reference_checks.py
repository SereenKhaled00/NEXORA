"""AUD-04 sub-points that need no adjudication decision.

1. Obvious reference errors: scan the Primary-Annotated Reference for malformed items (a reserved separator
   or a lone punctuation mark recorded as a job title). Annotation guideline section 4 says that when '#' or '|'
   appear in a source title the field must be flagged AMBIGUOUS instead of creating a malformed record, so the
   protocol-defined correction is: status -> AMBIGUOUS, value -> blank, with a note. No new label is written.
   Writes a format-corrected reference copy; the original file is not changed.
2. The 30 resumes excluded from skill evaluation: lists their status and the annotator notes.
"""
import os
import csv, re, sys
from pathlib import Path

CHECK = Path(os.environ.get('NEXORA_RQ2_CHECK', '02_RQ2_FINAL_CHECK'))
RA = Path(os.environ.get('NEXORA_REVIEWER_ANNOTATIONS', 'reviewer_annotations'))
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)


def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(p, rows, cols=None):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols or list(rows[0])); w.writeheader(); w.writerows(rows)


ref = load(CHECK / '03_REFERENCE_AND_RESULTS' / 'PRIMARY_ANNOTATED_REFERENCE_120.csv')
cols = list(ref[0])
NO_LETTER = re.compile(r'^[^A-Za-z]*$')

# 1) malformed items
issues, fix = [], {}
for r in ref:
    for f in ('job_titles', 'employment_records'):
        if r['status_' + f] != 'PRESENT':
            continue
        for item in r['gt_' + f].split(' | '):
            title = item.split('#')[0].strip() if f == 'employment_records' else item.strip()
            # a title-less record ('#2018#2020') is allowed by the guidelines; flag only a title made of symbols
            if title and NO_LETTER.match(title):
                issues.append({'resume_id': r['resume_id'], 'field': f, 'malformed_item': item,
                               'problem': f"job title recorded as the symbol '{title}'"})
                fix.setdefault(r['resume_id'], set()).add(f)
explain = {'|': "the source line reads 'Company Name | City , State <Title> <dates>'; the separator '|' was entered instead of the title",
           ')': "the source line ends with '(2014)'; the closing bracket was entered as a title"}
for i in issues:
    sym = i['problem'].split("'")[1]
    i['source_context'] = explain.get(sym, '')
    i['protocol_rule'] = "Guideline s.4: reserved separators in a title -> flag AMBIGUOUS, do not create a malformed record"
    i['correction_applied'] = 'field set to AMBIGUOUS (excluded); no label written'
write(OUT / 'REFERENCE_OBVIOUS_ERRORS.csv', issues)

corr = []
for r in ref:
    r = dict(r)
    for f in sorted(fix.get(r['resume_id'], ())):
        r['status_' + f] = 'AMBIGUOUS'; r['gt_' + f] = ''
        r['adjudication_notes'] = (r['adjudication_notes'] + f' | AUD-04 format correction: {f} contained a symbol recorded as a job title; set AMBIGUOUS per guideline s.4').strip(' |')
    corr.append(r)
write(OUT / 'PRIMARY_ANNOTATED_REFERENCE_120_FORMAT_CORRECTED.csv', corr, cols)

# 2) the 30 skill exclusions
notes = {}
for p in ('Layan_FIRST_REVIEW_60.csv', 'Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_FIRST_REVIEW_60.csv'):
    for r in load(RA / p):
        notes[r['resume_id']] = r.get('review_notes', '')
excl = [{'resume_id': r['resume_id'], 'primary_annotator': r['adjudicator_id'].replace('primary_annotator ', '').strip('()'),
         'status_skills': r['status_skills'], 'annotator_review_notes': notes.get(r['resume_id'], ''),
         'reference_notes': r['adjudication_notes']}
        for r in ref if r['status_skills'] != 'PRESENT']
write(OUT / 'SKILL_EXCLUSIONS_30.csv', excl)
print('malformed items', len(issues), 'resumes', sorted(fix), '| skill exclusions', len(excl))
