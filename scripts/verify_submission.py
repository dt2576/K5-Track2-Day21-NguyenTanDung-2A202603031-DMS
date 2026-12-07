"""Read-only completeness/privacy/reproducibility audit for a Day 21 submission.

File completeness is separate from the QC release decision. Rework/Hold snapshots
may be submitted honestly; this tool never fabricates review or changes labels.
"""
import argparse
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

import yaml
from defusedxml import ElementTree as ET
from dms_lab.manifests import load_manifest
from dms_lab.qc import Layer, QCInput, QC_ITEMS, decide


def read_rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(root):
    required = ['README.md', 'report.md', 'manifest/clips.csv', 'manifest/frame_map.csv',
                'qc/review_log.csv', 'qc/agreement.json', 'qc/qc_form.csv', 'qc/qc_summary.json',
                'qc/qc_input_before.yaml', 'qc/qc_input_after.yaml']
    required += [f'normalized/{n}' for n in ('states.csv', 'events.csv', 'unknown.csv',
                                             'landmarks.csv', 'faces.csv', 'normalization_report.json')]
    required += [f'qc/{s}/{n}' for s in ('before', 'after') for n in ('issues.csv', 'summary.json', 'report.html')]
    require(all((root/p).is_file() for p in required), 'Missing required submission files')
    man = load_manifest(root/'manifest')
    require(not man.errors, f'Manifest errors: {man.errors}')
    require(all(not r['task_id'] for r in man.frame_map), 'Public manifest contains server task IDs')
    export_counts, after_hashes = {}, set()
    for stage in ('before', 'after', 'overlap'):
        names = {f'day21-g01-{kind}-g01-{cid}'+('-r2' if stage == 'overlap' else '')+'.zip'
                 for cid in (['c1'] if stage == 'overlap' else ['c1', 'c2', 'c3'])
                 for kind in ('state', 'landmark')}
        require({p.name for p in (root/'exports'/stage).glob('*.zip')} == names, f'Incorrect ZIP set: {stage}')
        export_counts[stage] = len(names)
        for name in names:
            with zipfile.ZipFile(root/'exports'/stage/name) as z:
                require(z.namelist() == ['annotations.xml'], f'Non-annotation content in {name}')
                xml = z.read('annotations.xml')
            tree = ET.fromstring(xml)
            require(not tree.findall('.//owner') and not tree.findall('.//assignee'), f'Personal metadata in {name}')
            require(not re.search(rb'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', xml), f'Email in {name}')
            for p in ('meta/task/id', 'meta/job/id', 'meta/task/segments/segment/id', 'meta/task/segments/segment/url'):
                require(all(not n.text for n in tree.findall(p)), f'Server IDs/URLs in {name}')
            if stage == 'after':
                after_hashes.add(hashlib.sha256(xml).hexdigest())
    normalized = json.loads((root/'normalized/normalization_report.json').read_text(encoding='utf-8'))
    require(not normalized['blocked'] and not any(normalized['not_exported'].values()), 'Incomplete normalized coverage')
    require({x['sha256'] for x in normalized['inputs']} == after_hashes, 'Normalized output not from current AFTER ZIPs')
    counts = {n: len(read_rows(root/'normalized'/f'{n}.csv')) for n in ('states', 'landmarks', 'faces')}
    require(counts == {'states': 1440, 'landmarks': 600, 'faces': 12}, f'Unexpected normalized counts: {counts}')
    for n in ('landmarks', 'faces'):
        require(all(not r['task_id'] for r in read_rows(root/'normalized'/f'{n}.csv')), f'Server IDs in {n}')
    for stage in ('before', 'after'):
        issues = read_rows(root/'qc'/stage/'issues.csv')
        summary = json.loads((root/'qc'/stage/'summary.json').read_text(encoding='utf-8'))
        require(len(issues) == summary['flags_total'], f'Issue/summary mismatch: {stage}')
        require(all(not r['job_id'] and not r['review_url'] for r in issues), f'Server IDs in {stage} issues')
    review = read_rows(root/'qc/review_log.csv')
    require(len(review) >= 3 and len(review) == len({r['issue_id'] for r in review}), 'Insufficient/duplicate review rows')
    require(all(r['status'] in ('fixed', 'confirmed', 'false_positive', 'unresolved')
                and r['decision'] and r['evidence_ref'] and not r['job_id'] and not r['review_url'] for r in review), 'Invalid review log')
    form = read_rows(root/'qc/qc_form.csv')
    expected_form = {(cid, item) for cid, c in man.clips.items() for item in QC_ITEMS
                     if not c['source_uri'].startswith('stills:') or item in ('A6', 'A7', 'A8')}
    require({(r['clip_id'], r['item_id']) for r in form} == expected_form and len(form) == len(expected_form), 'Incomplete/duplicate QC form')
    require(all(r['result'] in ('pass', 'fail', 'n/a') and r['evidence'] and r['reviewer']
                and r['reviewed_at'] and r['version'] for r in form), 'Unsigned/blank QC row')
    results = {}
    for stage in ('before', 'after'):
        d = yaml.safe_load((root/'qc'/f'qc_input_{stage}.yaml').read_text(encoding='utf-8'))
        results[stage] = decide(QCInput(layers=[Layer(**l) for l in d['layers']], **{k: v for k, v in d.items() if k != 'layers'}))
    require(results == json.loads((root/'qc/qc_summary.json').read_text(encoding='utf-8')), 'QC summary differs from YAML policy results')
    for p in root.rglob('*'):
        if not p.is_file():
            continue
        require(p.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.mp4', '.env'), f'Media/credential file: {p}')
        if p.suffix != '.zip':
            text = p.read_text(encoding='utf-8')
            require(not re.search(r'/tasks/\d+|/jobs/\d+', text), f'Server link in {p}')
    return dict(submission_files_complete=True, export_counts=export_counts, normalized_counts=counts,
                review_statuses=dict(Counter(r['status'] for r in review)),
                qc_form_results=dict(Counter(r['result'] for r in form)),
                qc_decision=results['after']['decision'],
                quality_release_ready=results['after']['decision'] == 'Release',
                note='Completeness audit only; does not invent visual sign-off or turn agreement into accuracy.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=Path('submission'))
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    result = verify(args.input)
    text = json.dumps(result, ensure_ascii=False, indent=2)+'\n'
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding='utf-8')
    print(text)
