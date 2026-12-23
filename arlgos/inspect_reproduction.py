"""Inventory lab sweep tables or snapshot them into results/T26. Never write to the source."""
import argparse
import csv
import hashlib
import io
import json
import posixpath
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

DEFAULT = Path(r'C:\Users\User\Documents\GNN Traffic Control SUMO\runs\sweep_eval')
DESTINATION = Path(__file__).resolve().parents[1] / 'results' / 'T26' / 'reproduction'
TABLE = re.compile(r'(results_per_run|results_summary|robustness_summary)(?:_([a-z0-9_]+))?', re.I)


def csv_metadata(raw):
    if raw.startswith((b'\xff\xfe', b'\xfe\xff')):
        encoding = 'utf-16'
    else:
        try:
            raw.decode('utf-8-sig')
            encoding = 'utf-8-sig'
        except UnicodeDecodeError:
            encoding = 'cp1252'
    text = raw.decode(encoding)
    dialect = csv.Sniffer().sniff(text.splitlines()[0], delimiters=',;\t')
    rows = csv.reader(io.StringIO(text, newline=''), dialect)
    fields = next(rows)
    count = irregular = 0
    for row in rows:
        if row:
            count += 1
            irregular += len(row) != len(fields)
    if not count:
        raise ValueError('No data rows')
    return dict(header=fields, rows=count, irregular_rows=irregular, encoding=encoding,
                delimiter=dialect.delimiter)


def inventory(folder, output=None):
    """Separate per-run data, summaries and robustness tables. Never concatenate sweeps."""
    tables, files = {}, {}
    for path in sorted(folder.iterdir()):
        match = TABLE.fullmatch(path.stem)
        if not match or path.suffix.lower() not in ('.csv', '.xlsx') or not path.is_file():
            continue
        if path.resolve().parent != folder.resolve():
            raise ValueError('unexpected link: ' + path.name)
        raw = path.read_bytes()
        record = dict(kind=match[1], suffix=match[2], sha256=hashlib.sha256(raw).hexdigest(),
                      bytes=len(raw))
        if path.suffix.lower() == '.csv':
            record.update(csv_metadata(raw))
        else:
            with ZipFile(io.BytesIO(raw)) as z:
                doc = ET.fromstring(z.read('xl/workbook.xml'))
                record['sheets'] = [s.get('name') for s in doc.iter(S + 'sheet')]
        tables[path.name] = record
        files[path.name] = raw
        print(path.name, record.get('rows', record.get('sheets')), 'irregular', record.get('irregular_rows', 0))
    if not any(x['kind'].lower() == 'results_per_run' for x in tables.values()):
        raise ValueError('No results_per_run*.csv or .xlsx in ' + str(folder))
    print('Suffixes are file labels. Confirm networks, methods, conditions, checkpoints and seeds before scoring.')
    if output is not None:
        if folder.resolve() == output.resolve() or folder.resolve() in output.resolve().parents:
            raise ValueError('destination must be outside the source')
        manifest = json.dumps(tables, indent=2, sort_keys=True)
        key = hashlib.sha256(manifest.encode()).hexdigest()[:16]
        dest = output / key
        dest.mkdir(parents=True, exist_ok=True)
        files['manifest.json'] = (manifest + '\n').encode('utf-8')
        for name, raw in files.items():
            target = dest / name
            if target.exists():
                if target.read_bytes() != raw:
                    raise ValueError('archive changed: ' + name)
                continue
            with target.open('xb') as f:
                f.write(raw)
        print('Review before sharing:', dest)
    return tables

S = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def strings(element):
    return ''.join(t.text or '' for t in element.iter(S + 't'))


def preview(path, limit):
    with ZipFile(path) as book:
        shared = []
        if 'xl/sharedStrings.xml' in book.namelist():
            shared = [strings(t) for t in ET.fromstring(book.read('xl/sharedStrings.xml'))]
        paths = {r.get('Id'): r.get('Target') for r in ET.fromstring(book.read('xl/_rels/workbook.xml.rels'))}
        for sheet in ET.fromstring(book.read('xl/workbook.xml')).iter(S + 'sheet'):
            if sheet.get('state', 'visible') != 'visible':
                continue
            target = paths[sheet.get(R + 'id')]
            part = posixpath.normpath(posixpath.join('xl', target)).lstrip('/')
            print('\n', path.name, '/', sheet.get('name'))
            count = 0
            with book.open(part) as stream:
                for _, row in ET.iterparse(stream):
                    if row.tag != S + 'row':
                        continue
                    cells = []
                    for c in row.findall(S + 'c'):
                        value = c.findtext(S + 'v', '')
                        if c.get('t') == 'inlineStr':
                            value = strings(c)
                        elif c.get('t') == 's' and value:
                            value = shared[int(value)]
                        elif not value and c.find(S + 'f') is not None:
                            value = '[uncached formula]'
                        if value:
                            cells.append(c.get('r', '?') + '=' + ' '.join(value.split())[:100])
                    row.clear()
                    if cells:
                        print(' | '.join(cells[:20]))
                        count += 1
                        if count >= limit:
                            break


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('file', type=Path, nargs='?', default=DEFAULT, help='sweep_eval folder or one workbook')
    ap.add_argument('--snapshot', action='store_true', help='copy top-level sweep tables and a manifest only')
    ap.add_argument('--rows', type=int, default=4)
    args = ap.parse_args()
    if args.file.is_dir():
        inventory(args.file, DESTINATION if args.snapshot else None)
    elif args.file.is_file() and args.file.suffix.lower() in ('.xlsx', '.xlsm') and not args.snapshot and args.rows > 0:
        preview(args.file, args.rows)
    else:
        ap.error('expected a sweep_eval folder or a preview workbook: ' + str(args.file))
