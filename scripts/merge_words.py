#!/usr/bin/env python3
"""Merge a UTF-8 lexical CSV into GanaKosha's JSON dataset by stable record ID."""
import argparse, csv, json, hashlib
from pathlib import Path

FIELDS = ['id','headword','language','transliteration','meaning','pos','source','sourceId','license','status','kind']

def norm(value):
    return (value or '').strip()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', required=True, help='Input UTF-8 CSV path')
    parser.add_argument('--output', default='data/words.json', help='Output JSON path (default: data/words.json)')
    args = parser.parse_args()
    csv_path, out_path = Path(args.csv), Path(args.output)
    if not csv_path.exists():
        parser.error(f'CSV file not found: {csv_path}')
    existing = []
    if out_path.exists():
        existing = json.loads(out_path.read_text(encoding='utf-8'))
        if not isinstance(existing, list):
            raise SystemExit(f'Expected a JSON array in {out_path}')
    by_id = {str(r.get('id')): r for r in existing if r.get('id')}
    added = updated = skipped = 0
    with csv_path.open('r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not {'headword','language'}.issubset(set(reader.fieldnames)):
            raise SystemExit('CSV must contain at least the columns: headword, language')
        for line_no, row in enumerate(reader, start=2):
            headword, language = norm(row.get('headword')), norm(row.get('language')).lower()
            if not headword or language not in {'sa','hi'}:
                skipped += 1
                continue
            source = norm(row.get('source')) or 'Unspecified source'
            rid = norm(row.get('id'))
            if not rid:
                raw = '\0'.join([language, source, norm(row.get('sourceId')), headword])
                rid = f'{language}-' + hashlib.sha256(raw.encode('utf-8')).hexdigest()[:20]
            rec = {key: norm(row.get(key)) for key in FIELDS}
            rec.update({'id': rid, 'headword': headword, 'language': language,
                        'source': source, 'status': norm(row.get('status')) or 'automatic',
                        'kind': norm(row.get('kind')) or 'headword'})
            if rid in by_id:
                by_id[rid] = {**by_id[rid], **{k:v for k,v in rec.items() if v != ''}}
                updated += 1
            else:
                by_id[rid] = rec
                added += 1
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(list(by_id.values()), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Wrote {len(by_id)} records to {out_path} (added {added}, updated {updated}, skipped {skipped}).')

if __name__ == '__main__':
    main()
