"""Run the manifest-backed c1/replica pipeline on privacy-clean copies.

The original manifests and six received ZIPs are read-only. Output must be new.
This validates c1 only, never a complete group export. No CVAT/network access.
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


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def run(source: Path, manifests: Path, out: Path):
    if out.exists():
        raise ValueError('Choose a new output directory')
    man = load_manifest(manifests)
    if man.errors or set(man.clips) != {'g01-c1', 'g01-c1r', 'g01-c2', 'g01-c2r', 'g01-c3', 'g01-c3r'}:
        raise ValueError(f'Invalid g01 manifest: {man.errors}')
    out.mkdir(parents=True)
    md = out / 'manifest'
    md.mkdir()
    provenance = []
    for name in ('clips.csv', 'frame_map.csv'):
        raw = (manifests / name).read_bytes()
        rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        for row in rows:
            if 'task_id' in row:
                row['task_id'] = ''
        with (md / name).open('w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        provenance.append(dict(file=name, raw_sha256=digest(raw),
                               clean_sha256=digest((md / name).read_bytes())))
    for stage, suffix in [('before', ''), ('after', ' (1)'), ('overlap', '-r2')]:
        dest = out / 'exports' / stage
        dest.mkdir(parents=True)
        for kind in ('state', 'landmark'):
            name = f'day21-g01-{kind}-g01-c1{suffix}.zip'
            raw = (source / name).read_bytes()
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if z.namelist() != ['annotations.xml']:
                    raise ValueError(f'Unexpected members: {name}')
                xml = z.read('annotations.xml')
            root = ET.fromstring(xml)
            annotation_payload = [Writer.tostring(n) for n in root if n.tag in ('track', 'image')]
            meta = root.find('meta')
            if meta is not None:
                for parent in meta.iter():
                    for node in list(parent):
                        if node.tag in ('owner', 'assignee', 'username', 'email'):
                            parent.remove(node)
                for path in ('task/id', 'job/id', 'task/segments/segment/id',
                             'task/segments/segment/url', 'job/segments/segment/id', 'job/segments/segment/url'):
                    for node in meta.findall(path):
                        node.text = ''
            if annotation_payload != [Writer.tostring(n) for n in root if n.tag in ('track', 'image')]:
                raise ValueError('Annotation payload changed during privacy cleaning')
            clean = Writer.tostring(root, encoding='utf-8', xml_declaration=True)
            clean_name = f'day21-g01-{kind}-g01-c1'+('-r2' if stage == 'overlap' else '')+'.zip'
            with zipfile.ZipFile(dest / clean_name, 'x', compression=zipfile.ZIP_DEFLATED) as z:
                z.writestr('annotations.xml', clean)
            provenance.append(dict(file=name, stage=stage, raw_sha256=digest(raw),
                                   raw_xml_sha256=digest(xml), clean_xml_sha256=digest(clean),
                                   annotation_payload_preserved=True))
    for stage in ('before', 'after', 'overlap'):
        subprocess.run([sys.executable, '-m', 'dms_lab', 'normalize', '--input', str(out/'exports'/stage),
                        '--out', str(out/'work'/stage), '--manifest', str(md)], check=True)
        subprocess.run([sys.executable, '-m', 'dms_lab', 'check', '--input', str(out/'work'/stage),
                        '--out', str(out/'qc'/stage)], check=True)
    subprocess.run([sys.executable, '-m', 'dms_lab', 'compare', '--ref', str(out/'work/after'),
                    '--pred', str(out/'work/overlap'), '--intersect', '--out', str(out/'qc/agreement.json')], check=True)
    reports = {stage: json.loads((out/'work'/stage/'normalization_report.json').read_text(encoding='utf-8'))
               for stage in ('before', 'after', 'overlap')}
    validation = dict(scope='Manifest-backed c1 main/independent comparison only; not a complete group export',
                      group_export_coverage_complete=False,
                      blockers=['EXPORT_COVERAGE: c2/c3 original export ZIPs not present in this replay; prior supplied group reports retained separately'],
                      manifest_errors=man.errors, manifest_clips=sorted(man.clips), frame_map_rows=len(man.frame_map),
                      normalization_counts={s: r['counts'] for s, r in reports.items()},
                      not_exported={s: r['not_exported'] for s, r in reports.items()},
                      provenance=provenance,
                      permission_scope='License/permission references present in supplied manifest; original licensing evidence/media not inspected',
                      raw_inputs_modified=False,
                      note='Privacy cleaning removed personal metadata and server task/job identifiers only; all annotation payloads preserved.')
    (out/'qc/validation.json').write_text(json.dumps(validation, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    run(args.source, args.manifest, args.out)
