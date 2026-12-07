"""Read supplied QC/annotation files locally; build Quang's evidence handoff.

Does not normalize without the original manifest, change labels, or contact CVAT.
Run from the repo root. An existing output directory is refused.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

from defusedxml import ElementTree as ET

from dms_lab.qc import write_qc_form_template


def sha(data):
    return hashlib.sha256(data).hexdigest()


def csv_rows(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))


def write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def build(source: Path, out: Path):
    if out.exists():
        raise ValueError(f'Output already exists: {out}; choose a new --out directory')
    reports, inventories, report_bytes = {}, [], {}
    for stage in ('before', 'after'):
        name = f'group_{stage}.zip'
        raw = (source / name).read_bytes()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            expected = {f'group_{stage}/{n}' for n in ('issues.csv', 'summary.json', 'report.html')}
            if {n for n in z.namelist() if not n.endswith('/')} != expected:
                raise ValueError(f'Unexpected members in {name}')
            files = {n: z.read(f'group_{stage}/{n}') for n in ('issues.csv', 'summary.json', 'report.html')}
        issues = csv_rows(files['issues.csv'])
        summary = json.loads(files['summary.json'])
        if len(issues) != summary['flags_total']:
            raise ValueError(f'Issue count mismatch: {stage}')
        reports[stage] = {'issues': issues, 'summary': summary}
        report_bytes[stage] = files
        inventories.append({'file': name, 'sha256': sha(raw), 'kind': 'supplied_qc_report'})

    names = [
        'day21-after-g01-landmark-g01-c3.zip', 'day21-after-g01-state-g01-c3.zip',
        'day21-g01-state-g01-c3.zip', 'day21-g01-landmark-g01-c3.zip',
        'day21-g01-state-g01-c2 (1).zip', 'day21-g01-landmark-g01-c2 (1).zip',
        'day21-g01-state-g01-c2.zip', 'day21-g01-landmark-g01-c2.zip',
    ]
    c1_names = ['day21-g01-state-g01-c1-r2.zip', 'day21-g01-landmark-g01-c1-r2.zip',
                'day21-g01-landmark-g01-c1 (1).zip', 'day21-g01-state-g01-c1 (1).zip',
                'day21-g01-state-g01-c1.zip', 'day21-g01-landmark-g01-c1.zip']
    has_c1 = all((source / name).exists() for name in c1_names)
    if any((source / name).exists() for name in c1_names) and not has_c1:
        raise ValueError('Incomplete c1 input set; supply all six ZIPs')
    if has_c1:
        names.extend(c1_names)
    roots, xml_shas = {}, {}
    for name in names:
        raw = (source / name).read_bytes()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if z.namelist() != ['annotations.xml']:
                raise ValueError(f'Not an annotations-only ZIP: {name}')
            xml = z.read('annotations.xml')
        root = ET.fromstring(xml)
        roots[name], xml_shas[name] = root, sha(xml)
        stages = [s for s in reports if sha(xml)[:12] in reports[s]['summary']['meta']['annotation_version'].split(',')]
        if not stages and not name.endswith('-r2.zip'):
            raise ValueError(f'{name}: XML hash absent from supplied QC versions')
        inventories.append({'file': name, 'sha256': sha(raw), 'xml_sha256': sha(xml),
                            'task_name': root.findtext('meta/task/name'), 'matches_report_stages': stages})

    def attrs(box):
        return {a.get('name'): a.text for a in box.findall('attribute')}

    before_boxes = roots['day21-g01-state-g01-c2.zip'].findall('track/box')
    after_boxes = roots['day21-g01-state-g01-c2 (1).zip'].findall('track/box')
    if [int(b.get('frame')) for b in before_boxes] != list(range(480)) or [int(b.get('frame')) for b in after_boxes] != list(range(480)):
        raise ValueError('c2 XML is not dense 0..479; cannot inspect event change directly')
    true_before = [int(b.get('frame')) for b in before_boxes if attrs(b).get('phone_event') == 'true']
    true_after = [int(b.get('frame')) for b in after_boxes if attrs(b).get('phone_event') == 'true']
    if true_before != list(range(267, 296)) or true_after:
        raise ValueError('Unexpected phone_event change; human review required')

    old_images = {im.get('name'): im for im in roots['day21-g01-landmark-g01-c2.zip'].findall('image')}
    new_images = {im.get('name'): im for im in roots['day21-g01-landmark-g01-c2 (1).zip'].findall('image')}
    if old_images.keys() != new_images.keys() or len(new_images) != 4:
        raise ValueError('c2 image coverage differs')
    for name, im in new_images.items():
        shapes = im.findall('box') + im.findall('skeleton')
        groups = {s.get('group_id', '0') for s in shapes}
        points = [p.get('label') for s in im.findall('skeleton') for p in s.findall('points')]
        if (len(im.findall('box')) != 1 or len(im.findall('skeleton')) != 7
                or len(groups) != 1 or groups == {'0'}
                or Counter(points) != Counter(f'p{i}' for i in range(50))):
            raise ValueError(f'Unexpected c2 structure: {name}')
        if not all(s.get('group_id', '0') == '0' for s in old_images[name].findall('skeleton')):
            raise ValueError(f'BEFORE is not the expected ungrouped version: {name}')

    review_raw = (source / 'review_log.csv').read_bytes()
    reviews = csv_rows(review_raw)
    adjudication_raw = (source / 'adjudication_c1_hung.csv').read_bytes()
    adj = csv_rows(adjudication_raw)
    if any(r['decision'] not in (r['dung'], r['hung']) or not r['reason'].strip() for r in adj):
        raise ValueError('Adjudication has an unsupported or unexplained decision')
    for name, raw in [('review_log.csv', review_raw), ('adjudication_c1_hung.csv', adjudication_raw)]:
        inventories.append({'file': name, 'sha256': sha(raw), 'kind': 'supplied_review'})

    c1_audit = None
    if has_c1:
        from scripts.audit_c1_xml import audit, image_rows
        c1_audit = audit(roots, adj)
        real_name = 'g01-c1r_lapa_3955689260_0.jpg'
        image_rows(roots['day21-g01-landmark-g01-c1 (1).zip'], {real_name})
        old = next(im for im in roots['day21-g01-landmark-g01-c1.zip'].findall('image') if im.get('name') == real_name)
        if not any(s.get('label') == 'matphai' and s.get('group_id', '0') == '0' for s in old.findall('skeleton')):
            raise ValueError('Unexpected c1 BEFORE matphai group; human review required')

    fixed = {'EVENT_DURATION-356c578ac4', 'BAD_GROUP-2ea820fea3', 'BAD_GROUP-d88390ad3c',
             'BAD_GROUP-e3ed9adecb', 'BAD_GROUP-03f1aa999b'}
    if has_c1:
        fixed.update({'BAD_GROUP-77b83def2d', 'MISSING_POINT_ID-9710ee2c33'})
    for r in reviews:
        r['job_id'] = r['review_url'] = ''
        r['reviewer'] = 'Quang (ho tro cong cu; doi chieu XML/bao cao, chua xem media)'
        r['status'] = 'unresolved'
        r['decision'] = 'Chua du bang chung hinh anh de chot; can chu task doi chieu guideline.'
        if r['issue_id'] in fixed:
            r['status'] = 'fixed'
            if r['clip_id'] == 'g01-c1r':
                r['decision'] = 'XML BEFORE: matphai nam o group 0 nen thieu trong group face; AFTER 1 face + 7 skeleton cung group 11, du 50 ID. Hai flag cung mot loi goc group, khong cong trung. Chua danh gia vi tri/visibility theo anh.'
                r['evidence_ref'] = 'g01-c1r_lapa_3955689260_0.jpg; XML 5d7bfeadcae0 -> 9a877ff7558d; da doi chieu group va 50 ID.'
            elif r['rule_id'] == 'EVENT_DURATION':
                r['decision'] = 'Xac nhan loi nguong tren XML: phone_event true 267..295 = 29 frame; AFTER false tren ca 480 frame. Chua ket luan gaze hay bien hanh vi dung theo video.'
                r['evidence_ref'] = 'day21-g01-state-g01-c2.zip XML bb0a9012eb8e -> day21-g01-state-g01-c2 (1).zip XML 62670ae33fe7; task_frame 267..295. Chua co frame_map de xac nhan source_frame.'
            else:
                r['decision'] = 'Xac nhan sua cau truc tren XML export: BEFORE skeleton group=0; AFTER 1 face + 7 skeleton, cung group khac 0, du 50 ID. Chua danh gia vi tri/visibility theo anh.'
                image = r['evidence_ref'].split(' group ')[0]
                r['evidence_ref'] = f'{image}; XML 99cada869a2b -> 2c612a1a4f42; group cua ca 8 object da doi chieu.'
        elif r['rule_id'] == 'EVENT_DURATION':
            r['decision'] = 'Bao cao ghi partial_end=1, 12 frame tai bien clip: giu pending; can xac nhan partial_event tren CVAT, khong dem la event du nguong.'
        elif r['rule_id'] == 'VISIBILITY_MIN':
            r['decision'] = 'Can xem anh de phan biet occluded co bang chung va outside; khong coi flag bien mat hoac face_uid doi la da sua visibility.'
        else:
            r['decision'] = 'Flag khong con o AFTER nhung thieu ZIP c1 de doi chieu; chua xac nhan fixed.'

    a, b = (reports[s]['summary'] for s in ('before', 'after'))
    before_ids = {r['issue_id'] for r in reports['before']['issues']}
    after_ids = {r['issue_id'] for r in reports['after']['issues']}
    changes = []
    for iid in sorted(before_ids | after_ids):
        r = next(r for s in ('before', 'after') for r in reports[s]['issues'] if r['issue_id'] == iid)
        changes.append({'issue_id': iid, 'rule_id': r['rule_id'], 'clip_id': r['clip_id'],
                        'change': 'remaining' if iid in before_ids & after_ids else 'disappeared' if iid in before_ids else 'new',
                        'xml_fix_verified': iid in fixed})

    out.mkdir(parents=True)
    qc = out / 'qc'
    qc.mkdir()
    def write_json(name, data):
        (qc / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for stage, files in report_bytes.items():
        dest = qc / stage
        dest.mkdir()
        rows = reports[stage]['issues']
        sanitized = [{**r, 'job_id': '', 'review_url': ''} for r in rows]
        write_csv(dest / 'issues.csv', sanitized, list(rows[0]))
        (dest / 'summary.json').write_bytes(files['summary.json'])
        html = files['report.html'].decode('utf-8')
        html = re.sub(r'https?://[^\s<>"\']*/tasks/\d+/jobs/\d+[^\s<>"\']*', '#local-link-removed', html)
        html = re.sub(r'(<td>)\d+(\s*<a href="#local-link-removed")', r'\1\2', html)
        html = html.replace('\r\n', '\n').replace('\r', '\n')
        (dest / 'report.html').write_bytes(html.encode('utf-8'))
    write_csv(qc / 'review_log.csv', reviews, list(reviews[0]))
    write_csv(qc / 'flag_changes.csv', changes, list(changes[0]))
    write_json('source_inventory.json', inventories)
    if c1_audit is not None:
        write_json('agreement_xml_audit.json', c1_audit)
    write_json('comparison.json', {
        'basis': 'Supplied reports, with all available main XML hashes matched to report annotation_version; not a normalize/check rerun',
        'flags_before': a['flags_total'], 'flags_after': b['flags_total'],
        'disappeared': len(before_ids - after_ids), 'new': len(after_ids - before_ids), 'remaining': len(before_ids & after_ids),
        'xml_verified_fixed_flags': len(fixed), 'review_log_statuses': dict(Counter(r['status'] for r in reviews)),
        'units_before': a['units_checked'], 'units_after': b['units_checked'],
        'confirmed_error_rates': None, 'accuracy': 'not_evaluated',
        'c3_before_after_identical': all(xml_shas[f'day21-after-g01-{kind}-g01-c3.zip'] == xml_shas[f'day21-g01-{kind}-g01-c3.zip'] for kind in ('state', 'landmark')),
    })
    write_json('adjudication_summary.json', {
        'source': 'adjudication_c1_hung.csv', 'sha256': sha(adjudication_raw),
        'decision_rows': len(adj), 'distinct_frames': len({r['frame'] for r in adj}),
        'by_field': dict(Counter(r['field'] for r in adj)),
        'choose_dung': sum(r['decision'] == r['dung'] for r in adj),
        'choose_hung': sum(r['decision'] == r['hung'] for r in adj),
        'reviewer_as_supplied': sorted({r['reviewer'] for r in adj}),
        'agreement': 'See agreement_xml_audit.json (task-frame/image-name scope; missing original manifest)' if has_c1 else 'not_evaluated: missing independent c1 exports / agreement.json',
        'limitation': 'Decisions supplied by Hung, not visually re-reviewed by Quang; application status audited against main XML' if has_c1 else '46 selected disagreements are not an agreement denominator; application to final c1 export unverified',
    })
    reasons = ['Missing original clips.csv/frame_map.csv: BAD_FRAME_MAP; do not infer source frames or permission',
               'Missing c1 main exports and c1-r2 independent exports: EXPORT_COVERAGE',
               'Missing agreement.json; no agreement/accuracy metric can be established',
               'Six AFTER review flags still require visual adjudication',
               'Confirmed-error counts per state/landmark/event layer are not fully established']
    if has_c1:
        reasons = [r for r in reasons if not r.startswith(('Missing c1', 'Missing agreement.json'))]
        reasons.append('Official manifest-verified normalize/check/compare still pending; XML-only agreement audit available')
        if c1_audit['adjudication']['not_yet_applied_to_main_export']:
            reasons.append('Two supplied adjudication decisions do not match the main c1 export; confirm disposition with owner')
    write_json('qc_summary.json', {
        'producer': 'scripts/build_quang_handoff.py; handoff assessment, not dms_lab qc output',
        'before': {'decision': 'Hold', 'reasons': reasons, 'rates': None},
        'after': {'decision': 'Hold', 'reasons': reasons, 'rates': None},
        'note': 'Missing evidence does not mean zero errors. Rerun dms_lab qc from reviewed YAML once layer counts and reference are established.',
    })
    version = b['meta']['annotation_version']
    write_qc_form_template(qc / 'qc_form.csv', ['g01-c1', 'g01-c1r', 'g01-c2', 'g01-c2r', 'g01-c3', 'g01-c3r'], version, stills={'g01-c1r', 'g01-c2r', 'g01-c3r'})
    form = csv_rows((qc / 'qc_form.csv').read_bytes())
    for r in form:
        r['evidence'] = 'Chua du bang chung de chot muc nay; can manifest/media/reference va reviewer.'
        if r['clip_id'] == 'g01-c2' and r['item_id'] == 'B2':
            r['evidence'] = 'XML: phone 29 frame da doi true -> false; chua du bang chung cho tat ca event trong clip.'
        if r['clip_id'] in ('g01-c2', 'g01-c2r') and r['item_id'] == 'A6':
            r['evidence'] = 'XML AFTER: 1 face + 7 skeleton cung group, du 50 ID; visibility chua doi chieu anh nen chua chot A6.'
    write_csv(qc / 'qc_form.csv', form, list(form[0]))
    print(f'Wrote {out}: {len(reviews)} review rows, {len(fixed)} XML-verified fixed flags; QC Hold pending evidence')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True, help='Folder containing supplied reports/reviews/c2/c3 ZIPs; optional complete set of six c1 ZIPs')
    parser.add_argument('--out', type=Path, required=True, help='New evidence output directory')
    args = parser.parse_args()
    build(args.source, args.out)
