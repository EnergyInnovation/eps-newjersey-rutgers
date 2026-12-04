"""Reshape Rutgers' 4.0.4-layout CSVs to the published 4.0.6 layout (simple cases only).

For each file listed by `git diff` under InputData (minus EXCLUDE):
  - header row and row labels are taken from the committed 4.0.6 file (git HEAD);
  - values are Rutgers' own strings, matched by row label and by year/column name;
  - files whose header and row labels already match 4.0.6 are left as delivered;
  - columns 4.0.6 does not have (earlier years, blank trailing columns) are dropped.
A file is skipped, untouched, if any 4.0.6 column or data row has no Rutgers match.
Run from the repo root:  python -I _rutgers-overlay/fix_layout_simple.py [--dry-run]
"""
import csv, io, subprocess, sys

EXCLUDE = {  # handled separately
    # row label differs - needs checking
    'bldgs/SYDEC/SYDEC.csv', 'elec/DCCpUIiPL/DCCpUIiPL.csv',
    'io-model/BDCSoCaESoPbIC/BDCSoCbIC.csv', 'io-model/BDCSoCaESoPbIC/BESoP.csv',
    'io-model/BGDP/BGDP.csv', 'io-model/GaHEbIC/GaHEbIC-government.csv',
    'io-model/GaHEbIC/GaHEbIC-household.csv',
    # region rows listed differently
    'trans/RZSPbS/RZSPbS-frgt-hdv.csv', 'trans/RZSPbS/RZSPbS-frgt-ldv.csv',
    'trans/RZSPbS/RZSPbS-psgr-hdv.csv', 'trans/RZSPbS/RZSPbS-psgr-ldv.csv',
    'trans/VSbS/VSbS-freight.csv', 'trans/VSbS/VSbS-passenger.csv',
    # 4.0.6 needs data Rutgers' file lacks
    'plcy-schd/FoPITY/FoPITY-1.csv', 'plcy-schd/FoPITY/FoPITY-2.csv',
    'plcy-schd/FoPITY/FoPITY-2-WebApp.csv', 'plcy-schd/FoPITY/FoPITY-4.csv',
    'plcy-schd/FoPITY/FoPITY-5.csv', 'plcy-schd/FoPITY/FoPITY-6.csv',
    'trans/SYNoEVC/SYNoEVC.csv', 'trans/BAADTbVT/SYAADTbVT-freight.csv',
    'trans/BAADTbVT/SYAADTbVT-passengers.csv',
    'trans/BRZSPbS/BRZSPbS-frgt-hdv.csv', 'trans/BRZSPbS/BRZSPbS-frgt-ldv.csv',
}
RENAME = {'heavy or residual fuel oil (BTU)': 'heavy or residual oil (BTU)'}  # Rutgers label -> 4.0.6 label


def col_key(x):
    x = x.strip()
    try:
        n = float(x.replace('Year', ''))
        if n == int(n) and 1900 < n < 2200:
            return str(int(n))
    except ValueError:
        pass
    return x


def is_note(row):  # a text note row: label only, no values
    return not any(c.strip() for c in row[1:])


def main():
    dry = '--dry-run' in sys.argv
    names = subprocess.run(['git', 'diff', '--name-only', '-z', '--', 'InputData'],
                           capture_output=True, check=True).stdout.decode().split('\0')
    fixed, same, skipped = [], [], []
    for path in sorted(n for n in names if n.lower().endswith('.csv')):
        key = path[len('InputData/'):]
        if key in EXCLUDE:
            continue
        head_b = subprocess.run(['git', 'show', 'HEAD:' + path], capture_output=True, check=True).stdout
        bom = head_b.startswith(b'\xef\xbb\xbf')
        nl = '\r\n' if b'\r\n' in head_b else '\n'
        old = [r for r in csv.reader(io.StringIO(head_b.decode('utf-8-sig'), newline='')) if any(c.strip() for c in r)]
        with open(path, newline='', encoding='utf-8-sig') as f:
            new = [r for r in csv.reader(f) if any(c.strip() for c in r)]
        ohead = old[0]
        while ohead and not ohead[-1].strip():
            ohead = ohead[:-1]
        ncols = {}
        for i, c in enumerate(new[0][1:], 1):
            ncols.setdefault(col_key(c), i)
        missing = [c for c in ohead[1:] if col_key(c) not in ncols]
        olabs = {r[0].strip() for r in old[1:]}
        nhead = new[0]
        while nhead and (not nhead[-1].strip() or nhead[-1].startswith('Unnamed')):
            nhead = nhead[:-1]
        if (nhead == ohead
                and [r[0].strip() for r in new[1:]] == [r[0].strip() for r in old[1:] if not is_note(r)]):
            same.append(key); continue  # layout already matches 4.0.6; leave Rutgers' file as delivered
        nrows = {}
        for r in new[1:]:
            lab = r[0].strip()
            if lab not in olabs:
                lab = RENAME.get(lab, lab)
            nrows.setdefault(lab, []).append(r)
        out, problem, seen = [ohead], None, {}
        for r in old[1:]:
            lab = r[0].strip()
            if is_note(r) and lab not in nrows:
                continue  # 4.0.6 text note row; not data
            k = seen.get(lab, 0); seen[lab] = k + 1
            if lab not in nrows or k >= len(nrows[lab]):
                problem = 'no Rutgers row for %r' % lab; break
            src = nrows[lab][k]
            out.append([r[0]] + [src[ncols[col_key(c)]] if ncols[col_key(c)] < len(src) else '' for c in ohead[1:]] if not missing else None)
        extra = [l for l in nrows if l not in {r[0].strip() for r in old[1:]}]
        if missing:
            problem = '4.0.6 columns missing in Rutgers: %s' % missing[:3]
        elif extra and not problem:
            problem = 'Rutgers rows not in 4.0.6: %s' % extra[:3]
        if problem:
            skipped.append((key, problem)); continue
        buf = io.StringIO(newline='')
        csv.writer(buf, lineterminator=nl).writerows(out)
        data = (b'\xef\xbb\xbf' if bom else b'') + buf.getvalue().encode('utf-8')
        if not dry:
            with open(path, 'wb') as f:
                f.write(data)
        fixed.append((key, len(new[0]) - len(ohead), len(new) - len(out)))
    print('reshaped: %d   already in 4.0.6 layout: %d   skipped: %d' % (len(fixed), len(same), len(skipped)))
    for k, dc, dr in fixed:
        print('  FIX  %-55s columns dropped %d, rows dropped %d' % (k, dc, dr))
    for k, p in skipped:
        print('  SKIP %-55s %s' % (k, p))


if __name__ == '__main__':
    main()
