"""Rebuild a complete g01 submission from 6 BEFORE, 6 AFTER and 2 overlap ZIPs.

Read-only raw sources; strips personal/server metadata on copies, preserves labels,
then runs the existing normalize/check/compare CLI. Never contacts CVAT.
"""
import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as Writer

from defusedxml import ElementTree as ET
from dms_lab.manifests import load_manifest


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def run(source, manifest, out, work):
    man = load_manifest(manifest)
    if man.errors or len(man.clips) != 6 or len(man.frame_map) != 1452:
        raise ValueError(f'Invalid group manifest: {man.errors}')
    if work.exists() or (out / 'normalized').exists():
        raise ValueError('Choose new --work and --out paths; normalized output already exists')
    expected = {s: [f'day21-g01-{kind}-g01-{cid}'+('-r2' if s == 'overlap' else '')+'.zip'
                    for cid in (['c1'] if s == 'overlap' else ['c1', 'c2', 'c3'])
                    for kind in ('state', 'landmark')] for s in ('before', 'after', 'overlap')}
    for stage, names in expected.items():
        if {p.name for p in (source/stage).glob('*.zip')} != set(names):
            raise ValueError(f'Incorrect export set for {stage}')
    provenance = []
    for name in ('clips.csv', 'frame_map.csv'):
        raw = (manifest/name).read_bytes()
        rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        for row in rows:
            if 'task_id' in row:
                row['task_id'] = ''
        target = out/'manifest'/name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        provenance.append(dict(file=name, raw_sha256=sha(raw), clean_sha256=sha(target.read_bytes())))
    for stage, names in expected.items():
        for name in names:
            raw = (source/stage/name).read_bytes()
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if z.namelist() != ['annotations.xml']:
                    raise ValueError(f'Unexpected ZIP content: {name}')
                xml = z.read('annotations.xml')
            root = ET.fromstring(xml)
            payload = [Writer.tostring(n) for n in root if n.tag in ('track', 'image')]
            meta = root.find('meta')
            if meta is None:
                raise ValueError(f'No metadata: {name}')
            for parent in meta.iter():
                for node in list(parent):
                    if node.tag in ('owner', 'assignee', 'username', 'email'):
                        parent.remove(node)
            for path in ('task/id', 'job/id', 'task/segments/segment/id', 'task/segments/segment/url',
                         'job/segments/segment/id', 'job/segments/segment/url'):
                for node in meta.findall(path):
                    node.text = ''
            if payload != [Writer.tostring(n) for n in root if n.tag in ('track', 'image')]:
                raise ValueError('Annotation payload changed')
            clean = Writer.tostring(root, encoding='utf-8', xml_declaration=True)
            target = out/'exports'/stage/name
            target.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(target, 'w', compression=zipfile.ZIP_DEFLATED) as z:
                z.writestr('annotations.xml', clean)
            provenance.append(dict(stage=stage, file=name, raw_sha256=sha(raw),
                                   raw_xml_sha256=sha(xml), clean_xml_sha256=sha(clean),
                                   annotation_payload_preserved=True))
    outputs = {s: out/'normalized' if s == 'after' else work/s for s in expected}
    for stage, target in outputs.items():
        subprocess.run([sys.executable, '-m', 'dms_lab', 'normalize', '--input', str(out/'exports'/stage),
                        '--out', str(target), '--manifest', str(out/'manifest')], check=True)
        report = json.loads((target/'normalization_report.json').read_text(encoding='utf-8'))
        if stage != 'overlap' and any(report['not_exported'].values()):
            raise ValueError(f'Incomplete merged coverage in {stage}')
        subprocess.run([sys.executable, '-m', 'dms_lab', 'check', '--input', str(target),
                        '--out', str(out/'qc'/stage)], check=True)
    subprocess.run([sys.executable, '-m', 'dms_lab', 'compare', '--ref', str(outputs['after']),
                    '--pred', str(outputs['overlap']), '--intersect', '--out', str(out/'qc/agreement.json')], check=True)
    for item in provenance:
        path = source/item['stage']/item['file'] if 'stage' in item else manifest/item['file']
        if sha(path.read_bytes()) != item['raw_sha256']:
            raise ValueError('Raw source changed')
    report = dict(scope='Full g01 replay from all 14 received exports and supplied manifest',
                  export_counts={s: len(v) for s, v in expected.items()}, coverage_complete=True,
                  raw_inputs_modified=False, provenance=provenance,
                  normalized_after='normalized/',
                  note='Annotation payload unchanged; privacy metadata removed. Checker flags are not accuracy or a release decision.')
    (out/'qc/group_pipeline_validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True, help='Folder with before/after/overlap subfolders')
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--work', type=Path, required=True)
    args = parser.parse_args()
    run(args.source, args.manifest, args.out, args.work)
