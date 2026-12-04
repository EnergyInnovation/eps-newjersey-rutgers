"""Give Rutgers' CSVs the published 4.0.6 header and row-label text where only label text differs.

These 13 files have the same number of rows and columns in Rutgers' version and in 4.0.6, in the
same order; only the label wording differs (e.g. "New Jersey (subregion1)" vs "subregion1",
"2014.0" vs "2014"). Header row and first column are taken from git HEAD; every value cell is
Rutgers' own string, by position. A file whose shape differs is left untouched and reported.
Run from the repo root:  python -I _rutgers-overlay/fix_layout_labels.py [--dry-run]
"""
import csv, io, subprocess, sys

FILES = [
    'bldgs/SYDEC/SYDEC.csv', 'elec/DCCpUIiPL/DCCpUIiPL.csv',
    'io-model/BDCSoCaESoPbIC/BDCSoCbIC.csv', 'io-model/BDCSoCaESoPbIC/BESoP.csv',
    'io-model/BGDP/BGDP.csv', 'io-model/GaHEbIC/GaHEbIC-government.csv',
    'io-model/GaHEbIC/GaHEbIC-household.csv',
    'trans/RZSPbS/RZSPbS-frgt-hdv.csv', 'trans/RZSPbS/RZSPbS-frgt-ldv.csv',
    'trans/RZSPbS/RZSPbS-psgr-hdv.csv', 'trans/RZSPbS/RZSPbS-psgr-ldv.csv',
    'trans/VSbS/VSbS-freight.csv', 'trans/VSbS/VSbS-passenger.csv',
]


def rows(text):
    return [r for r in csv.reader(io.StringIO(text, newline='')) if any(c.strip() for c in r)]


def trim(r):
    while r and not r[-1].strip():
        r = r[:-1]
    return r


def main():
    dry = '--dry-run' in sys.argv
    for key in FILES:
        path = 'InputData/' + key
        head_b = subprocess.run(['git', 'show', 'HEAD:' + path], capture_output=True, check=True).stdout
        nl = '\r\n' if b'\r\n' in head_b else '\n'
        bom = head_b.startswith(b'\xef\xbb\xbf')
        old = rows(head_b.decode('utf-8-sig'))
        with open(path, 'rb') as f:
            cur = f.read()
        new = rows(cur.decode('utf-8-sig'))
        oh, nh = trim(old[0]), trim(new[0])
        if len(old) != len(new) or len(oh) != len(nh):
            print('SKIP  %-48s shape differs: 4.0.6 %dx%d, Rutgers %dx%d' % (key, len(old), len(oh), len(new), len(nh)))
            continue
        out = [oh] + [[o[0]] + n[1:len(oh)] for o, n in zip(old[1:], new[1:])]
        buf = io.StringIO(newline='')
        csv.writer(buf, lineterminator=nl).writerows(out)
        data = (b'\xef\xbb\xbf' if bom else b'') + buf.getvalue().encode('utf-8')
        relabeled = sum(1 for o, n in zip(old[1:], new[1:]) if o[0] != n[0]) + sum(1 for a, b in zip(oh, nh) if a != b)
        if data != cur and not dry:
            with open(path, 'wb') as f:
                f.write(data)
        print('%s %-48s labels changed: %d' % ('SAME ' if data == cur else 'FIX  ', key, relabeled))


if __name__ == '__main__':
    main()
