"""Put start-year input files on the 4.0.6 start year (2024), from Rutgers' own forecast files.

Rule (Olivia, 2026-12-04): every start-year file is on a 2024 basis; where Rutgers has a forecast
file for the same quantity, the start-year file takes its 2024 column.

  SYCEU  start-year building energy    <- BCEU-<building type>-<component>.csv, 2024 column
  SYAADTbVT start-year vehicle distance <- BAADTbVT-<cargo>.csv, 2024 column
  SYNoEVC start-year EV chargers        <- BNoEVC.csv (4.0.6 layout: the whole row, 2024 first)

Layout (header, row labels, row order) comes from the published 4.0.6 file at --base-ref.
Run from the repo root:  python -I _rutgers-overlay/build_start_year.py [--base-ref bdd1be9] [--dry-run]
"""
import argparse, csv, io, subprocess

YEAR = '2024'


def rows(text):
    return [r for r in csv.reader(io.StringIO(text, newline='')) if any(c.strip() for c in r)]


def read(path):
    with open(path, 'rb') as fh:
        return rows(fh.read().decode('utf-8-sig'))


def base(ref, path):
    b = subprocess.run(['git', 'show', '%s:%s' % (ref, path)], capture_output=True, check=True).stdout
    return rows(b.decode('utf-8-sig')), ('\r\n' if b'\r\n' in b else '\n')


def yr(c):
    try:
        return str(int(float(c)))
    except ValueError:
        return c.strip()


def col(table, year=YEAR):
    """{row label: value} for one year column."""
    i = [yr(c) for c in table[0]].index(year)
    return {r[0].strip(): r[i] for r in table[1:]}


def write(path, out, nl, dry):
    buf = io.StringIO(newline='')
    csv.writer(buf, lineterminator=nl).writerows(out)
    if not dry:
        with open(path, 'wb') as fh:
            fh.write(buf.getvalue().encode('utf-8'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base-ref', default='bdd1be9')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    # SYCEU: rows = fuels, columns = components
    comp = {'heating': 'heating', 'cooling & ventilation': 'cooling', 'lighting': 'lighting',
            'appliances': 'appl', 'other': 'other'}
    fuel_alias = {'heavy or residual fuel oil (BTU)': 'heavy or residual oil (BTU)'}
    for bt in ('urban-residential', 'rural-residential', 'commercial'):
        path = 'InputData/bldgs/SYCEU/SYCEU-%s.csv' % bt
        old, nl = base(a.base_ref, path)
        src = {c: col(read('InputData/bldgs/BCEU/BCEU-%s-%s.csv' % (bt, f))) for c, f in comp.items()}
        env = col(read('InputData/bldgs/BCEU/BCEU-all-envelope.csv'))
        out, changed = [old[0]], 0
        for r in old[1:]:
            fuel = r[0].strip()
            new = [r[0]]
            for j, c in enumerate(old[0][1:], 1):
                c = c.strip()
                if c == 'envelope':
                    v = env.get(fuel, env.get(fuel_alias.get(fuel, fuel)))
                else:
                    v = src[c].get(fuel, src[c].get(fuel_alias.get(fuel, fuel)))
                assert v is not None, (bt, fuel, c)
                changed += abs(float(v) - float(r[j])) > 1e-6 * max(abs(float(r[j])), 1)
                new.append(v)
            out.append(new)
        write(path, out, nl, a.dry_run)
        tot_old = sum(float(x) for r in old[1:] for x in r[1:])
        tot_new = sum(float(x) for r in out[1:] for x in r[1:])
        print('%-58s cells changed %2d | total %.4g -> %.4g BTU (%+.1f%%)' % (path, changed, tot_old, tot_new, 100 * (tot_new / tot_old - 1)))

    # SYAADTbVT: one column, rows = vehicle types
    for cargo in ('passengers', 'freight'):
        path = 'InputData/trans/BAADTbVT/SYAADTbVT-%s.csv' % cargo
        old, nl = base(a.base_ref, path)
        src = col(read('InputData/trans/BAADTbVT/BAADTbVT-%s.csv' % cargo))
        out = [old[0]] + [[r[0], src[r[0].strip()]] for r in old[1:]]
        write(path, out, nl, a.dry_run)
        print('%-58s %s' % (path, ', '.join('%s %s' % (r[0], r[1]) for r in out[1:3])))

    # SYNoEVC: 4.0.6 layout is the charger forecast row; the model reads the first value (2024)
    path = 'InputData/trans/SYNoEVC/SYNoEVC.csv'
    old, nl = base(a.base_ref, path)
    src = read('InputData/trans/BNoEVC/BNoEVC.csv')
    idx = {yr(c): i for i, c in enumerate(src[0])}
    out = [old[0], [old[1][0]] + [src[1][idx[yr(c)]] for c in old[0][1:]]]
    write(path, out, nl, a.dry_run)
    print('%-58s 2024 value %s (published 4.0.6: %s)' % (path, out[1][1], old[1][1]))


if __name__ == '__main__':
    main()
