"""Tercume partiyalari.

  python batches.py split            # stringtable_en.csv -> batches/bNNN.json (unikal ingilisce metnler)
  python batches.py merge            # tr/bNNN.json -> stringtable_tr.csv (yoxlama ile)
  python batches.py status

batches/bNNN.json : {"0": "english", "1": ...}   (acar = unikal metnin nomresi)
tr/bNNN.json      : {"0": "türkçe", ...}         (eyni acarlar; olmayan acar = ingilisce qalir)
"""
import csv, json, os, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'stringtable_en.csv')
BDIR = os.path.join(ROOT, 'batches')
TDIR = os.path.join(ROOT, 'tr')
OUT = os.path.join(ROOT, 'stringtable_tr.csv')
INDEX = os.path.join(BDIR, 'index.json')
BATCH_CHARS = 6000

TOKEN = re.compile(r'#[A-Z0-9_]+#|%[0-9]*[dsxf]|%0x|</?[a-z0-9]+>|\[(?:RET|QUESTION_ACTION|QUESTION_SELECT|HIT_\d)\]|\{[^}]*\}|\\n')


def skip(e):
    """Tercume edilmeyecekler: titrler, lisenziyalar, bos/simvol."""
    return ('<h1>' in e or 'License' in e or 'Copyright (C)' in e or len(e) > 4000
            or not re.search(r'[A-Za-z]{2}', e))


def split():
    rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
    uniq = []
    seen = set()
    # prioritet: pc_group, sonra qisa (UI) -> uzun (dialoq)
    for r in sorted(rows, key=lambda r: (r['group'] != 'stringtable_en_pc_group', len(r['english']))):
        e = r['english']
        if e in seen or skip(e):
            continue
        seen.add(e); uniq.append(e)
    os.makedirs(BDIR, exist_ok=True)
    batches, cur, size = [], {}, 0
    for i, e in enumerate(uniq):
        cur[str(i)] = e; size += len(e)
        if size >= BATCH_CHARS:
            batches.append(cur); cur, size = {}, 0
    if cur:
        batches.append(cur)
    for n, b in enumerate(batches, 1):
        json.dump(b, open(os.path.join(BDIR, f'b{n:03d}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(uniq, open(INDEX, 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{len(uniq)} unikal metn, {len(batches)} partiya')


def check(en, tr):
    a = sorted(TOKEN.findall(en)); b = sorted(TOKEN.findall(tr))
    errs = []
    if a != b:
        errs.append(f'teqler ferqli: {a} != {b}')
    if en.count('\n') and not tr.count('\n'):
        errs.append('setir kecidleri itib')
    return errs


def load_tr():
    uniq = json.load(open(INDEX, encoding='utf-8'))
    m, bad = {}, 0
    for f in sorted(glob.glob(os.path.join(TDIR, 'b*.json'))):
        src = json.load(open(os.path.join(BDIR, os.path.basename(f)), encoding='utf-8'))
        tr = json.load(open(f, encoding='utf-8'))
        for k, v in tr.items():
            if k not in src:
                print(f'{os.path.basename(f)}: namelum acar {k}'); bad += 1; continue
            e = src[k]
            errs = check(e, v)
            if errs:
                print(f'{os.path.basename(f)}[{k}]: {"; ".join(errs)}\n   EN: {e[:120]}\n   TR: {v[:120]}'); bad += 1
                continue
            m[e] = v
    return uniq, m, bad


def merge():
    uniq, m, bad = load_tr()
    rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
    n = 0
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['group', 'id', 'english', 'turkish']); w.writeheader()
        for r in rows:
            r['turkish'] = m.get(r['english'], '')
            n += bool(r['turkish']); w.writerow(r)
    print(f'{len(m)}/{len(uniq)} unikal tercume, {n}/{len(rows)} setir, {bad} xeta -> {OUT}')


def check_one(name):
    """Bir partiyani yoxla: python batches.py check b005"""
    src = json.load(open(os.path.join(BDIR, f'{name}.json'), encoding='utf-8'))
    tr = json.load(open(os.path.join(TDIR, f'{name}.json'), encoding='utf-8'))
    bad = 0
    for k, v in tr.items():
        if k not in src:
            print(f'namelum acar {k}'); bad += 1; continue
        for e in check(src[k], v):
            print(f'[{k}] {e}\n   EN: {src[k][:150]}\n   TR: {v[:150]}'); bad += 1
    missing = [k for k in src if k not in tr]
    print(f'{name}: {len(tr)}/{len(src)} tercume, {len(missing)} eksik, {bad} xeta')
    if missing:
        print('eksik acarlar:', ', '.join(missing[:50]))


def status():
    nb = len(glob.glob(os.path.join(BDIR, 'b*.json'))); nt = len(glob.glob(os.path.join(TDIR, 'b*.json')))
    print(f'partiya {nt}/{nb} tercume olunub')


if __name__ == '__main__':
    if sys.argv[1] == 'check':
        check_one(sys.argv[2])
    else:
        {'split': split, 'merge': merge, 'status': status}[sys.argv[1]]()
