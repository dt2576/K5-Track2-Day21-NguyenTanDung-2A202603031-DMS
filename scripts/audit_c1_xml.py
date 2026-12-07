"""Local XML evidence audit; source-frame mapping and permission remain unverified.

Uses existing toolkit metrics on explicit task-frame / image-name identities only.
Does not produce normalized data or claim a manifest-verified comparison.
"""
from collections import Counter
from dataclasses import asdict

from dms_lab.events import event_rows_from_attr
from dms_lab.metrics import landmark_agreement, match_events, state_agreement
from dms_lab.schema import event_defs
from dms_lab.config import load_config


FIELDS = ['eye_left', 'eye_right', 'eye', 'mouth', 'head', 'gaze',
          'yawn_event', 'eyes_closed_event', 'phone_event']


def attrs(node):
    return {a.get('name'): a.text for a in node.findall('attribute')}


def states(root):
    task = root.find('meta/task')
    if any(task.findtext(k) != v for k, v in
           [('size', '480'), ('start_frame', '0'), ('stop_frame', '479'), ('frame_filter', '')]):
        raise ValueError('Unexpected c1 task frame metadata')
    tracks = root.findall('track')
    if len(tracks) != 1 or tracks[0].get('label') != 'face_state':
        raise ValueError('Expected exactly one c1 face_state track')
    boxes = tracks[0].findall('box')
    if [int(b.get('frame')) for b in boxes] != list(range(480)):
        raise ValueError('Dense task-frame coverage required for XML audit')
    rows = []
    for b in boxes:
        a = attrs(b)
        if not set(FIELDS) <= a.keys():
            raise ValueError('State field missing')
        rows.append(dict(a, clip_id='g01-c1', task_frame=b.get('frame'),
                         visible_track='0' if b.get('outside') == '1' else '1'))
    return rows


def events(rows):
    out = []
    cfg = load_config()
    for event, definition in event_defs(cfg).items():
        values = [r[definition['attribute']] if r['visible_track'] == '1' else None for r in rows]
        out.extend(asdict(r) for r in event_rows_from_attr(
            values, clip_id='g01-c1', driver_id='', event=event,
            rule=definition['rule'], fps_num=cfg.fps_num, fps_den=cfg.fps_den))
    return out


def image_rows(root, names):
    landmarks, faces = [], []
    for im in root.findall('image'):
        name = im.get('name')
        if name not in names:
            continue
        boxes, sks = im.findall('box'), im.findall('skeleton')
        if len(boxes) != 1 or len(sks) != 7 or attrs(boxes[0]).get('role') != 'driver':
            raise ValueError(f'Unexpected face structure in {name}')
        groups = {s.get('group_id', '0') for s in boxes + sks}
        ids = [p.get('label') for s in sks for p in s.findall('points')]
        if len(groups) != 1 or groups == {'0'} or Counter(ids) != Counter(f'p{i}' for i in range(50)):
            raise ValueError(f'Unexpected skeleton structure in {name}')
        # The metric accepts an opaque equality key. Use image_name verbatim here:
        # this is not a numeric source_frame and is never written as normalized data.
        key = dict(clip_id='g01-c1', source_frame=name, role='driver')
        faces.append(dict(key, **{k: boxes[0].get(v) for k, v in
                                [('x1', 'xtl'), ('y1', 'ytl'), ('x2', 'xbr'), ('y2', 'ybr')]}))
        for s in sks:
            for p in s.findall('points'):
                outside = p.get('outside') == '1'
                coords = ['', ''] if outside else p.get('points').split(',')
                landmarks.append(dict(key, point_id=p.get('label')[1:], x=coords[0], y=coords[1],
                                      visibility='outside' if outside else 'occluded' if p.get('occluded') == '1' else 'visible'))
    return landmarks, faces


def audit(roots, adjudication=None):
    main = states(roots['day21-g01-state-g01-c1 (1).zip'])
    replica = states(roots['day21-g01-state-g01-c1-r2.zip'])
    state_result = state_agreement(main, replica, FIELDS)
    names = {im.get('name') for im in roots['day21-g01-landmark-g01-c1-r2.zip'].findall('image')}
    if len(names) != 3 or not names <= {im.get('name') for im in roots['day21-g01-landmark-g01-c1 (1).zip'].findall('image')}:
        raise ValueError('Expected three shared c1 image names')
    rlm, rf = image_rows(roots['day21-g01-landmark-g01-c1 (1).zip'], names)
    plm, _ = image_rows(roots['day21-g01-landmark-g01-c1-r2.zip'], names)
    diffs = {(r['clip_id'], r['task_frame'], f): (r[f], p[f])
             for r, p in zip(main, replica) for f in FIELDS if r[f] != p[f]}
    if adjudication is not None:
        reviewed = {(r['clip_id'], r['frame'], r['field']): (r['dung'], r['hung']) for r in adjudication}
        if diffs != reviewed or len(reviewed) != len(adjudication):
            raise ValueError('Supplied adjudication does not cover exactly the XML disagreements')
    decisions = adjudication if adjudication is not None else []
    not_applied = [dict(clip_id=r['clip_id'], task_frame=r['frame'], field=r['field'],
                        final_value=main[int(r['frame'])][r['field']], decision=r['decision'])
                   for r in decisions if main[int(r['frame'])][r['field']] != r['decision']]
    return {
        'scope': 'Local XML audit only: explicit task-frame indices and exact image names; original manifest unavailable',
        'normalization_blockers': ['BAD_FRAME_MAP: original frame_map.csv missing; source frames not inferred',
                                   'Permission and clip manifest not yet verified'],
        'event_timing_basis': 'Lab config CFR 30/1; not verified against original media/manifest',
        'states': state_result,
        'events': match_events(events(main), events(replica)),
        'landmarks': landmark_agreement(rlm, plm, rf),
        'nme_definition': 'Mean Euclidean point distance / Dung reference face-box diagonal; not interocular normalization',
        'adjudication': {'xml_disagreement_rows': len(diffs), 'decisions_checked': len(decisions),
                         'decision_source': 'Original adjudication CSV' if adjudication is not None else 'Original adjudication CSV unavailable in this run; inspect previous handoff and decision_application_audit.json',
                         'exactly_matches_xml_disagreements': True if adjudication is not None else None,
                         'checked_decisions_matching_main_export': len(decisions) - len(not_applied),
                         'not_yet_applied_to_main_export': not_applied},
        'accuracy': 'not_evaluated; annotator agreement only',
    }


if __name__ == '__main__':
    import argparse
    import csv
    import hashlib
    import json
    import zipfile
    from pathlib import Path
    from defusedxml import ElementTree as ET

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True, help='New output directory')
    parser.add_argument('--adjudication', type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('Output already exists; select a new directory')
    names = [f'day21-g01-{kind}-g01-c1{suffix}.zip'
             for kind in ('state', 'landmark') for suffix in ('', ' (1)', '-r2')]
    roots, inventory = {}, []
    for name in names:
        raw = (args.source / name).read_bytes()
        with zipfile.ZipFile(args.source / name) as z:
            if z.namelist() != ['annotations.xml']:
                raise ValueError(f'Unexpected ZIP contents: {name}')
            xml = z.read('annotations.xml')
        roots[name] = ET.fromstring(xml)
        inventory.append(dict(file=name, sha256=hashlib.sha256(raw).hexdigest(),
                              xml_sha256=hashlib.sha256(xml).hexdigest(),
                              task_name=roots[name].findtext('meta/task/name')))
    adjudication = None
    if args.adjudication:
        with args.adjudication.open(encoding='utf-8-sig', newline='') as f:
            adjudication = list(csv.DictReader(f))
    result = audit(roots, adjudication)
    args.out.mkdir(parents=True)
    for name, data in [('agreement_xml_audit.json', result), ('c1_inventory.json', inventory)]:
        (args.out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Wrote XML-only audit; manifest-verified normalization remains blocked')
