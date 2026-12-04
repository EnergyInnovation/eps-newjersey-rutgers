"""Build the policy schedule files (FoPITY) in the 4.0.6 layout with Rutgers' custom rows.

Rules (Olivia, 2026-12-03/04):
  - Keep the 4.0.6 rows and 2025-2100 columns (read from git HEAD).
  - A row takes Rutgers' values only if Rutgers changed it from EI's 4.0.4 file by more than
    rounding (ROUND_TOL). Every other row keeps published 4.0.6 values.
  - Rutgers' values stay on their calendar years (no shifting); 2021-2024 are dropped.
  - No policy applies before 2027: 2025 and 2026 are set to 0, except for on/off (boolean)
    policies, listed in BOOLEAN.
  - Only Schedules 4, 5 and 6 are built. Schedules 1 and 2 stay as published 4.0.6.
  - Rows Rutgers has that 4.0.6 does not are left out and listed.
  - Rows that differ from EI's 4.0.4 only by rounding are listed, and kept at 4.0.6 values.

Run from the repo root:
  python -I _rutgers-overlay/build_fopity.py --rutgers <Rutgers FoPITY folder, 4.0.4 layout>
         --base404 <EI NJ 4.0.4 FoPITY folder> [--dry-run]
  Rutgers: ../state-eps-models/eps-newjersey/InputData/plcy-schd/FoPITY (branch NJ-DEP)
  EI 4.0.4: git -C ../state-eps-data archive 4.0.4 NJ/plcy-schd/FoPITY | tar -x -C <somewhere>
Writes a row-by-row log to _rutgers-overlay/fopity-log.csv.
"""
import argparse, csv, io, os, subprocess

DIR = 'InputData/plcy-schd/FoPITY/'
SCHEDULES = ['4', '5', '6']  # the schedules Rutgers' scenarios use; 1 and 2 stay as published 4.0.6 (Olivia, 2026-12-04)
WEBAPP = []               # no WebApp schedule file is rebuilt
NKEY = 4
ZERO_YEARS = ['2025', '2026']
BOOLEAN = {'elec ban new power plants', 'elec ban new power plant retrofits'}
# Rutgers (4.0.4) row -> 4.0.6 row, where 4.0.6 renamed the policy. Olivia, 2026-12-04: Rutgers' standard
# stays on the renewable portfolio standard (RPS) levers; the clean electricity standard (CES) rows stay
# as published. 4.0.4's 'Boolean Use Non BAU RPS Qualifying Resource Definitions' is
# 'Boolean Use Non BAU Elec Portfolio Qualifying Definitions[RPS]' in 4.0.6 (checked in both EPS.mdl).
RENAMED = {('elec non BAU RPS qualifying resources', '', '', ''):
           ('elec non BAU elec portfolio qualifying definitions', 'RPS', '', '')}
ROUND_TOL = 0.0011        # EI's files carry 3 decimals; a gap this small is re-rounding


def rows(b):
    return [r for r in csv.reader(io.StringIO(b.decode('utf-8-sig'), newline='')) if any(c.strip() for c in r)]


def key(r):
    return tuple(c.strip() for c in r[:NKEY])


def index(rs, name):
    d = {}
    for r in rs[1:]:
        assert key(r) not in d, '%s: duplicate row %s' % (name, key(r))
        d[key(r)] = r
    return d


def head(name):
    b = subprocess.run(['git', 'show', 'HEAD:' + DIR + name], capture_output=True, check=True).stdout
    return rows(b), ('\r\n' if b'\r\n' in b else '\n')


def read(folder, name):
    with open(os.path.join(folder, name), 'rb') as fh:
        return rows(fh.read())


def write(name, out, nl, dry):
    buf = io.StringIO(newline='')
    csv.writer(buf, lineterminator=nl).writerows(out)
    if not dry:
        with open(DIR + name, 'wb') as fh:
            fh.write(buf.getvalue().encode('utf-8'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rutgers', required=True)
    ap.add_argument('--base404', required=True)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    log = [['schedule', 'Policy', 'Subscript 1', 'Subscript 2', 'Subscript 3', 'action',
            'Rutgers 2025', 'Rutgers 2026', 'written 2025', 'written 2026', 'written 2027', 'published 4.0.6 2027']]
    built = {}
    for s in SCHEDULES:
        name = 'FoPITY-%s.csv' % s
        old, nl = head(name)
        rut, base = read(a.rutgers, name), read(a.base404, name)
        ri, bi, oi = index(rut, name), index(base, name), index(old, name)
        for d in (ri, bi):
            for k4, k6 in RENAMED.items():
                if k4 in d:
                    assert k6 not in d
                    d[k6] = d.pop(k4)
        assert rut[0] == base[0], name
        rcol = {c.strip(): i for i, c in enumerate(rut[0])}
        years = [c.strip() for c in old[0][NKEY:]]
        n = dict(taken=0, zeroed=0, boolean=0, rounding=0)
        out, taken = [old[0]], set()
        for r in old[1:]:
            k = key(r)
            src = ri.get(k)
            b = bi.get(k)
            if src is None:
                gap = 0
            elif b is None:
                gap = 9
            else:
                gap = max(abs(float(x) - float(y)) for x, y in zip(src[NKEY:], b[NKEY:]))
            if gap == 0:
                out.append(r)
                continue
            if gap <= ROUND_TOL:
                n['rounding'] += 1
                log.append([s, *k, 'kept 4.0.6 (Rutgers differs from EI 4.0.4 only by rounding)',
                            src[rcol['2025']], src[rcol['2026']], r[NKEY], r[NKEY + 1], r[NKEY + 2], r[NKEY + 2]])
                out.append(r)
                continue
            vals = [src[rcol[y]] for y in years]
            act = 'Rutgers values'
            if k[0] in BOOLEAN:
                n['boolean'] += 1
                act += ' (on/off policy, 2025-2026 kept)'
            else:
                for y in ZERO_YEARS:
                    i = years.index(y)
                    if float(vals[i]) != 0:
                        vals[i] = '0'
                        act = 'Rutgers values, 2025-2026 set to 0'
                n['zeroed'] += act.endswith('set to 0')
            n['taken'] += 1
            taken.add(k)
            log.append([s, *k, act, src[rcol['2025']], src[rcol['2026']], vals[0], vals[1], vals[2], r[NKEY + 2]])
            out.append(r[:NKEY] + vals)
        for k in ri:
            if k not in oi:
                changed = k not in bi or any(float(x) != float(y) for x, y in zip(ri[k][NKEY:], bi[k][NKEY:]))
                why = 'Rutgers changed it' if changed else 'EI 4.0.4 row, unchanged by Rutgers'
                log.append([s, *k, 'left out: no such row in 4.0.6 (%s)' % why, '', '', '', '', '', ''])
        built[s] = (index(out, name), taken, years)
        write(name, out, nl, a.dry_run)
        print('%s: %d rows | Rutgers rows written %d (2025-26 zeroed in %d; on/off kept %d) | rounding-only, kept 4.0.6: %d | 4.0.6 values: %d'
              % (name, len(out) - 1, n['taken'], n['zeroed'], n['boolean'], n['rounding'], len(out) - 1 - n['taken']))
    for s in WEBAPP:
        # WebApp form is (Year, Imp %) pairs. For each row written above: (2025,0), (2026,0), the 2027
        # schedule value, then Rutgers' own pairs after 2027. Other rows keep the 4.0.6 pairs.
        name = 'FoPITY-%s-WebApp.csv' % s
        old, nl = head(name)
        ri = index(read(a.rutgers, name), name)
        wide, taken, years = built[s]
        width, out, m = len(old[0]), [old[0]], 0
        for r in old[1:]:
            k = key(r)
            if k not in taken:
                out.append(r)
                continue
            assert k in ri, k
            src = [c.strip() for c in ri[k][NKEY:]]
            pairs = [(src[i], src[i + 1]) for i in range(0, len(src) - 1, 2) if src[i] and int(float(src[i])) > 2027]
            w = wide[k]
            lead = [(y, w[NKEY + years.index(y)]) for y in ('2025', '2026', '2027')]
            flat = [c for p in lead + pairs for c in p]
            assert len(flat) <= width - NKEY, k
            out.append(r[:NKEY] + flat + [''] * (width - NKEY - len(flat)))
            m += 1
        write(name, out, nl, a.dry_run)
        print('%s: %d rows | rebuilt from Rutgers pairs: %d' % (name, len(out) - 1, m))
    if not a.dry_run:
        with open('_rutgers-overlay/fopity-log.csv', 'w', newline='', encoding='utf-8') as fh:
            csv.writer(fh).writerows(log)
    print('log rows:', len(log) - 1)


if __name__ == '__main__':
    main()
