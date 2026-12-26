"""AUD-04: automated, rule-based adjudication of the 36 double-labelled RQ2 resumes.

What it does
  For every field on which the two label files differ, it decides from the source PDF text, using the written
  rules in RULES_AUD04_AUTOMATED_v1.md, which of the two files' items are supported. Every decision is logged
  with its rule and its evidence.

What it does NOT do
  * It is not human adjudication. The two label files were prepared with AI assistance; no person decides here.
  * It never reads the system's predictions and never imports the Nexora parser, vocabulary, bridge or blocklist.
  * It never adds a label that neither file contains, and it never changes a field on which both files agree.

usage:
  python aud04_automated_adjudication.py --labels DIR --pdfs DIR --esco skills_en.csv --reference REF120.csv --out DIR
"""
import argparse, csv, glob, hashlib, json, os, random, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rq2_shared_v2 import FIELDS, UNJUDGEABLE, norm, split_items, validate_cell  # unchanged scoring helpers

csv.field_size_limit(10 ** 8)
FIRST = ('Layan_FIRST_REVIEW_60.csv', 'Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_FIRST_REVIEW_60.csv')
SECOND = ('Layan_SECOND_REVIEW_18.csv', 'Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_SECOND_REVIEW_18.csv')


def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(p, rows, cols=None):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols or list(rows[0])); w.writeheader(); w.writerows(rows)


# ------------------------------------------------------------------ source text
SUMMARY_HEAD = re.compile(r'^(professional |executive |career |personal )?(summary|profile|overview|focus|objective)'
                          r'( of (qualifications|skills))?$', re.I)
WORK_HEAD = re.compile(r'^((professional|work|relevant|military|employment|related|additional|other|volunteer) )?'
                       r'(experience|history)$|^employment$', re.I)
OTHER_HEAD = re.compile(r'^((core|key|technical|professional|additional|skill|summary of) )*'
                        r'(skills?|highlights|qualifications|strengths|accomplishments|education( and training)?|languages'
                        r'|certifications|interests|affiliations|activities( and honors)?|publications|awards)$', re.I)


def kind(line):
    s = re.sub(r'[^A-Za-z ]+', ' ', line); s = re.sub(r'\s+', ' ', s).strip()
    if not s or len(s.split()) > 4 or re.search(r'[.,;\d]', line):
        return None
    if WORK_HEAD.match(s):
        return 'work'
    if re.match(r'^education', s, re.I) and OTHER_HEAD.match(s):
        return 'education'
    if OTHER_HEAD.match(s) or re.match(r'^summary of (skills|qualifications)$', s, re.I):
        return 'statement'
    if SUMMARY_HEAD.match(s):
        return 'summary'
    return None


def read_lines(path):
    with pymupdf.open(path) as d:
        return [l.strip() for p in d for l in p.get_text().split('\n') if l.strip()]


def sections(lines):
    """[(kind, heading, line)] - the heading in force for every line; text before the first heading is 'top'."""
    k, h, out = 'top', '', []
    for l in lines:
        n = kind(l)
        if n:
            k, h = n, l
            continue
        out.append((k, h, l))
    return out


# ------------------------------------------------------------------ ESCO labels (raw ESCO file, not the system vocabulary)
def key(t):
    t = unicodedata.normalize('NFKC', t).casefold().replace('&', ' and ')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9+#]+', ' ', t)).strip()


def singular(t):
    """inflection only: plural -> singular, word by word (no stemming, no synonyms)."""
    def one(w):
        if len(w) > 4 and w.endswith('ies'):
            return w[:-3] + 'y'
        if len(w) > 3 and w.endswith('s') and not w.endswith(('ss', 'us', 'is')):
            return w[:-1]
        return w
    return ' '.join(one(w) for w in t.split())


class Esco:
    def __init__(self, path):
        self.of_label = defaultdict(set)   # surface form -> concept URIs
        self.forms = defaultdict(set)      # preferred label -> surface forms
        self.level = {}
        self.uri = {}
        for r in load(path):
            p = norm(r['preferredLabel']); self.level[p] = r['reuseLevel']; self.uri[p] = r['conceptUri']
            for a in [r['preferredLabel']] + (r['altLabels'] or '').split('\n') + (r['hiddenLabels'] or '').split('\n'):
                k = singular(key(a))
                if k:
                    self.of_label[k].add(r['conceptUri']); self.forms[p].add(k)


def skill_evidence(label, sec, esco):
    """-> (code, matched form, section kind, line excerpt). Codes: SUPPORTED, AMBIGUOUS_ALIAS, DUTY_ONLY, NO_EVIDENCE"""
    texts = defaultdict(list)
    for k, h, l in sec:
        texts[k].append(l)
    blobs = {k: ' ' + singular(key(' '.join(v))) + ' ' for k, v in texts.items()}
    hits = [(f, k) for f in sorted(esco.forms.get(label, ())) for k, b in blobs.items() if f' {f} ' in b]
    if not hits:
        return 'NO_EVIDENCE', '', '', ''
    uniq = [(f, k) for f, k in hits if len(esco.of_label[f]) == 1]
    if not uniq:
        f, k = max(hits, key=lambda x: (len(x[0]), x[0], x[1])); return 'AMBIGUOUS_ALIAS', f, k, ''
    stated = [(f, k) for f, k in uniq if k not in ('work', 'education')]
    if esco.level.get(label) == 'transversal' and not stated:
        f, k = max(uniq, key=lambda x: (len(x[0]), x[0], x[1])); return 'DUTY_ONLY', f, k, excerpt(blobs[k], f)
    f, k = max(stated or uniq, key=lambda x: (len(x[0]), x[0], x[1]))
    return 'SUPPORTED', f, k, excerpt(blobs[k], f)


def excerpt(blob, form, w=30):
    i = blob.find(f' {form} '); return '...' + blob[max(0, i - w): i + len(form) + w].strip() + '...'


# ------------------------------------------------------------------ employment headers
MON = r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?'
DATE = rf'(?:{MON}\s*(?:19|20)\d{{2}}|\d{{1,2}}/(?:19|20)\d{{2}}|(?:19|20)\d{{2}})'
RANGE = re.compile(rf'({DATE})\s+(?:to|-|–|—)\s+({DATE}|current|present)\b', re.I)
US = 'AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC'
PLACE = re.compile(r',\s*(?:' + US.replace(' ', '|') + r')\b')
BOILER = re.compile(r'company name|city\s*,\s*state(\s*,\s*[A-Z][a-z ]+)?|\bcity\b(?!\w)|(?<=\s)state\s*$', re.I)


def clean_slot(t):
    t = BOILER.sub(' ', t); t = re.sub(r'[^\x00-\x7f]+', ' ', t)
    return re.sub(r'\s+', ' ', t).strip(' ,-|:;')


def job_headers(sec):
    """Employment headers printed by the resume template: a date range in a work section whose own line or one of the
    next two lines carries the employer placeholder 'Company Name'. Title slots: the rest of the date line; the header
    lines up to the placeholder (whole line, and the part before the placeholder); and the line above when the date line
    starts with the dates and carries the placeholder itself, or when nothing else is printed. A slot that is a full
    sentence (ends with '.') or a 'City, ST' place is not a title."""
    L = []                                            # join 'June 2015' / 'to' / 'August 2015'
    for k, h, l in sec:
        if len(L) >= 2 and re.fullmatch(r'to|-|–', L[-1][2], re.I) and re.fullmatch(DATE, L[-2][2], re.I):
            a = L.pop(); b = L.pop(); L.append((b[0], b[1], f'{b[2]} to {l}'))
        else:
            L.append((k, h, l))
    out, seen = [], {}
    for i, (k, h, l) in enumerate(L):
        m = RANGE.search(l)
        if k != 'work' or not m:
            continue
        window = [x[2] for x in L[i:i + 3]]
        pos = next((j for j, t in enumerate(window) if 'company name' in t.lower()), None)
        if pos is None:
            continue
        slots = [clean_slot(l[:m.start()] + ' ' + l[m.end():])]
        if pos:
            slots += [clean_slot(t) for t in window[1:pos + 1]]
            slots += [clean_slot(re.split(r'company name', window[pos], flags=re.I)[0])]
        slots = [s for s in slots if s]
        if i and (not slots or (pos == 0 and m.start() == 0)):
            slots.append(clean_slot(L[i - 1][2]))
        slots = list(dict.fromkeys(s for s in slots if s and not s.endswith('.') and not PLACE.search(s)))
        s, e = norm(m.group(1)), norm(m.group(2))
        dup = (s, e) in seen and seen[(s, e)] != h    # the same employment printed again under a second work heading
        seen.setdefault((s, e), h)
        if not dup:
            out.append({'start': s, 'end': e, 'slots': [norm(x) for x in slots], 'line': l})
    return out


def structural_support(field, headers):
    """multiset of the items of this field that the printed employment headers support"""
    c = Counter()
    for h in headers:
        if field == 'dates':
            c[h['start']] += 1; c[h['end']] += 1
        elif field == 'job_titles':
            for t in h['slots']:
                c[t] += 1
        else:
            for t in h['slots']:
                c[f"{t}#{h['start']}#{h['end']}"] += 1
    return c


def summary_rule(sec):
    run = defaultdict(list)
    for k, h, l in sec:
        if k == 'summary':
            run[h].append(l)
    for h, ls in run.items():
        if len(' '.join(ls).split()) >= 8:
            return True, f"heading '{h}' followed by: {' '.join(ls)[:80]}..."
    return False, 'no summary-type heading followed by a paragraph'


# ------------------------------------------------------------------ decisions
def decide(field, r1, r2, sec, esco):
    """-> (status, value, basis, [item log])"""
    s1, s2 = r1['status_' + field], r2['status_' + field]
    if s1 in UNJUDGEABLE and s2 in UNJUDGEABLE:
        return s1, r1['gt_' + field], 'R0 both files mark the field as unjudgeable: unchanged', []
    if field == 'summary_present':
        ok, ev = summary_rule(sec)
        return ('PRESENT', 'true', 'S1', [('true', 'KEEP', 'S1', ev)]) if ok else ('ABSENT', 'false', 'S1', [('false', 'KEEP', 'S1', ev)])
    a, b = (Counter(split_items(r['gt_' + field], field)) if r['status_' + field] == 'PRESENT' else Counter() for r in (r1, r2))
    both, log = a & b, []
    abstained = s1 in UNJUDGEABLE or s2 in UNJUDGEABLE
    kept = Counter(both)
    for x in both.elements():
        log.append((x, 'KEEP', 'R1', 'listed by both files'))
    extra = list(((a | b) - both).elements())
    if field == 'skills':
        forms = {}
        for x in list(both) + extra:
            forms[x] = skill_evidence(x, sec, esco)
        for x in extra:
            code, form, where, ev = forms[x]
            wider = [y for y in forms if y != x and forms[y][0] == 'SUPPORTED' and form and f' {form} ' in f' {forms[y][1]} ' and form != forms[y][1]]
            if code == 'SUPPORTED' and wider and only_inside(form, [forms[y][1] for y in wider], sec):
                log.append((x, 'DROP', 'K4', f"'{form}' occurs only inside the more specific '{forms[wider[0]][1]}'"))
            elif code == 'SUPPORTED':
                kept[x] += 1; log.append((x, 'KEEP', 'K1', f"'{form}' in {where} section: {ev}"))
            else:
                rule = {'AMBIGUOUS_ALIAS': 'K2', 'DUTY_ONLY': 'K3', 'NO_EVIDENCE': 'K1'}[code]
                log.append((x, 'DROP', rule, {'AMBIGUOUS_ALIAS': f"'{form}' is a label of several ESCO concepts",
                                              'DUTY_ONLY': f"transversal skill, only implied by duties: {ev}",
                                              'NO_EVIDENCE': 'no ESCO label of this concept in the PDF text'}[code]))
    else:
        room = structural_support(field, job_headers(sec)) - both
        for x in extra:
            if room[x] > 0:
                room[x] -= 1; kept[x] += 1; log.append((x, 'KEEP', 'E1', 'printed in an employment header'))
            else:
                log.append((x, 'DROP', 'E1', 'not printed in an (unrepeated) employment header'))
        if abstained and any(l[1] == 'DROP' for l in log):
            return 'AMBIGUOUS', '', 'E2 one file abstained and not every listed item is verifiable', log
    if not kept:
        return 'AMBIGUOUS', '', 'R2 no listed item is supported by the source text', log
    return 'PRESENT', kept, 'item decisions', log


def only_inside(form, wider, sec):
    blob = ' ' + singular(key(' '.join(l for _, _, l in sec))) + ' '
    for w in wider:
        blob = blob.replace(f' {w} ', ' ~ ')
    return f' {form} ' not in blob


def original_case(items, r1, r2, field):
    m = {}
    for r in (r1, r2):
        for t in str(r['gt_' + field]).split(' | '):
            m.setdefault(norm(t), t.strip())
    return ' | '.join(m[x] for x in items.elements())


def main():
    ap = argparse.ArgumentParser()
    for a in ('labels', 'pdfs', 'esco', 'reference', 'out'):
        ap.add_argument('--' + a, type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    first = {r['resume_id']: r for f in FIRST for r in load(a.labels / f)}
    second = {r['resume_id']: r for f in SECOND for r in load(a.labels / f)}
    ref = load(a.reference); cols = list(ref[0])
    assert len(first) == 120 and len(second) == 36 and len(ref) == 120
    pdf = {os.path.basename(p)[:-4]: p for p in glob.glob(str(a.pdfs / '**' / '*.pdf'), recursive=True)}
    esco = Esco(a.esco)
    SEC = {i: sections(read_lines(pdf[i])) for i in second}

    # ---- adjudicate
    fields, items, new = [], [], {}
    for rid in sorted(second):
        r1, r2 = first[rid], second[rid]
        for f in FIELDS:
            same = r1['status_' + f] == r2['status_' + f] and \
                (r1['status_' + f] != 'PRESENT' or Counter(split_items(r1['gt_' + f], f)) == Counter(split_items(r2['gt_' + f], f)))
            if same:
                continue
            st, val, basis, log = decide(f, r1, r2, SEC[rid], esco)
            if isinstance(val, Counter):
                val = original_case(val, r1, r2, f)
            new[(rid, f)] = (st, val, basis)
            n = Counter(l[1] for l in log)
            fields.append({'resume_id': rid, 'field': f, 'status_file_1': r1['status_' + f], 'status_file_2': r2['status_' + f],
                           'items_kept': n['KEEP'], 'items_dropped': n['DROP'], 'adjudicated_status': st,
                           'adjudicated_value': val, 'basis': basis})
            for x, d, rule, ev in log:
                v1 = split_items(r1['gt_' + f], f); v2 = split_items(r2['gt_' + f], f)
                items.append({'resume_id': rid, 'field': f, 'item': x, 'in_file_1': int(x in v1), 'in_file_2': int(x in v2),
                              'decision': d, 'rule': rule, 'evidence': ev})
    write(a.out / 'AUD04_FIELD_DECISIONS.csv', fields); write(a.out / 'AUD04_ITEM_DECISIONS.csv', items)

    # ---- adjudicated reference (copy of the format-corrected 120 reference; only disputed fields of the 36 change)
    out, errs = [], []
    for r in ref:
        r = dict(r); rid = r['resume_id']
        for f in FIELDS:
            if (rid, f) in new:
                st, val, basis = new[(rid, f)]
                r['status_' + f], r['gt_' + f] = st, val
        if rid in second:
            r['adjudication_notes'] = (r['adjudication_notes'] + ' | AUD-04: disputed fields decided by the automated rules v1 (not human)').strip(' |')
        for f in FIELDS:
            errs += [f'{rid}: {e}' for e in validate_cell(f, r['status_' + f], r['gt_' + f], r['adjudication_notes'])]
        out.append(r)
    if errs:
        sys.exit('invalid adjudicated reference:\n' + '\n'.join(errs[:20]))
    write(a.out / 'REFERENCE_120_WITH_36_AUTOMATED_ADJUDICATED.csv', out, cols)

    # ---- controls: how do the same rules behave where both files already agree? (no predictions involved)
    ctl = []
    agree, neg = Counter(), Counter()
    rnd = random.Random(42); ids = sorted(second)
    sk = {i: set(split_items(first[i]['gt_skills'], 'skills')) | set(split_items(second[i]['gt_skills'], 'skills')) for i in ids}
    for i in ids:
        x1, x2 = (set(split_items(r[i]['gt_skills'], 'skills')) if r[i]['status_skills'] == 'PRESENT' else set() for r in (first, second))
        for x in sorted(x1 & x2):
            agree[skill_evidence(x, SEC[i], esco)[0]] += 1
        pool = sorted(set().union(*[sk[j] for j in ids if j != i]) - sk[i])
        for x in rnd.sample(pool, 10):
            neg[skill_evidence(x, SEC[i], esco)[0]] += 1
    ctl.append({'control': 'skills listed by BOTH files', 'field': 'skills', 'n_items': sum(agree.values()), 'supported': agree['SUPPORTED'], 'detail': json.dumps(dict(agree))})
    ctl.append({'control': 'skills taken from OTHER resumes (seed 42, 10 per resume)', 'field': 'skills', 'n_items': sum(neg.values()), 'supported': neg['SUPPORTED'], 'detail': json.dumps(dict(neg))})
    for f in ('job_titles', 'dates', 'employment_records'):
        n = k = 0; miss = []
        for i in ids:
            if (i, f) in new or first[i]['status_' + f] != 'PRESENT':
                continue
            c = Counter(split_items(first[i]['gt_' + f], f)); s = structural_support(f, job_headers(SEC[i]))
            n += sum(c.values()); k += sum((c & s).values())
            if c - s: miss.append(i)
        ctl.append({'control': 'items of fields on which BOTH files agree', 'field': f, 'n_items': n, 'supported': k, 'detail': 'resumes with an unsupported item: ' + ', '.join(miss)})
    n = k = 0; miss = []
    for i in ids:
        if (i, 'summary_present') in new:
            continue
        n += 1; g = first[i]['status_summary_present'] == 'PRESENT'; ok = summary_rule(SEC[i])[0] == g; k += ok
        if not ok: miss.append(i)
    ctl.append({'control': 'fields on which BOTH files agree', 'field': 'summary_present', 'n_items': n, 'supported': k, 'detail': 'different: ' + ', '.join(miss)})
    write(a.out / 'AUD04_RULE_CONTROLS.csv', ctl)

    print('disputed fields', len(fields), dict(Counter(x['field'] for x in fields)))
    print('status after', dict(Counter((x['field'], x['adjudicated_status']) for x in fields)))
    for c in ctl:
        print(c['field'], '|', c['control'], '|', c['supported'], '/', c['n_items'], '|', c['detail'])


if __name__ == '__main__':
    main()
