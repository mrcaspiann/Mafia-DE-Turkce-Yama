"""fonts_*_gui.sds icindeki GFx sriftlerine Turk herflerini (ğ Ğ ı İ ş Ş) elave edir.

  python font_patch.py <orijinal.sds> <cixis.sds> [onizleme.png]

Yeni glifler movcud gliflerin parcalarindan qurulur:
  ş/Ş = s/S + ç/Ç-nin qarmagi,  ı = i - noqte,  İ = I + Ż-nin noqtesi,
  ğ/Ğ = g/G + qovs (˘), qovs č/Č-nin karonunun olcusune gore cekilir.
"""
import os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mafia_stbl as m
import gfx_fonts as gf


# ------------------------------------------------------------------ bits
class BitReader:
    def __init__(self, d, o=0):
        self.d, self.p = d, o * 8

    def ub(self, n):
        v = 0
        for _ in range(n):
            v = (v << 1) | ((self.d[self.p >> 3] >> (7 - (self.p & 7))) & 1); self.p += 1
        return v

    def sb(self, n):
        if n == 0:
            return 0
        v = self.ub(n)
        return v - (1 << n) if v & (1 << (n - 1)) else v

    def align(self):
        self.p = (self.p + 7) & ~7

    @property
    def byte(self):
        return self.p >> 3


class BitWriter:
    def __init__(self):
        self.bits = []

    def ub(self, n, v):
        assert 0 <= v < (1 << n) or n == 0 and v == 0, (n, v)
        self.bits += [(v >> (n - 1 - i)) & 1 for i in range(n)]

    def sb(self, n, v):
        assert -(1 << (n - 1)) <= v < (1 << (n - 1)), (n, v)
        self.ub(n, v & ((1 << n) - 1))

    def bytes(self):
        b = self.bits + [0] * (-len(self.bits) % 8)
        return bytes(int(''.join(map(str, b[i:i + 8])), 2) for i in range(0, len(b), 8))


def sbits(*vals):
    n = 1
    for v in vals:
        while not (-(1 << (n - 1)) <= v < (1 << (n - 1))):
            n += 1
    return n


# ------------------------------------------------------------------ shapes
def parse_shape(d):
    """Glif SHAPE -> subpath siyahisi: {'fill':(f0,f1), 'start':(x,y), 'edges':[('L',x,y)|('Q',cx,cy,x,y)]} (mutleq)."""
    br = BitReader(d)
    nf, nl = br.ub(4), br.ub(4)
    x = y = 0; fill = (0, 0); paths = []; cur = None
    while True:
        if br.ub(1) == 0:
            flags = br.ub(5)
            if flags == 0:
                break
            new, ls, f1, f0, mv = [(flags >> i) & 1 for i in (4, 3, 2, 1, 0)]
            assert not new
            if mv:
                n = br.ub(5); x, y = br.sb(n), br.sb(n)
            fs0, fs1 = fill
            if f0: fs0 = br.ub(nf)
            if f1: fs1 = br.ub(nf)
            if ls: br.ub(nl)
            fill = (fs0, fs1)
            cur = {'fill': fill, 'start': (x, y), 'edges': []}; paths.append(cur)
        else:
            if cur is None:
                cur = {'fill': fill, 'start': (x, y), 'edges': []}; paths.append(cur)
            if br.ub(1):  # straight
                n = br.ub(4) + 2
                if br.ub(1):
                    dx, dy = br.sb(n), br.sb(n)
                elif br.ub(1):
                    dx, dy = 0, br.sb(n)
                else:
                    dx, dy = br.sb(n), 0
                x += dx; y += dy; cur['edges'].append(('L', x, y))
            else:
                n = br.ub(4) + 2
                cdx, cdy, adx, ady = br.sb(n), br.sb(n), br.sb(n), br.sb(n)
                cx, cy = x + cdx, y + cdy; x, y = cx + adx, cy + ady
                cur['edges'].append(('Q', cx, cy, x, y))
    return [p for p in paths if p['edges']]


def encode_shape(paths):
    bw = BitWriter(); bw.ub(4, 1); bw.ub(4, 0)
    fill = (0, 0); x = y = 0
    for p in paths:
        sx, sy = p['start']; f0c, f1c = p['fill'][0] != fill[0], p['fill'][1] != fill[1]
        bw.ub(1, 0); bw.ub(1, 0); bw.ub(1, 0); bw.ub(1, int(f1c)); bw.ub(1, int(f0c)); bw.ub(1, 1)
        n = sbits(sx, sy); bw.ub(5, n); bw.sb(n, sx); bw.sb(n, sy)
        if f0c: bw.ub(1, p['fill'][0])
        if f1c: bw.ub(1, p['fill'][1])
        fill = p['fill']; x, y = sx, sy
        for e in p['edges']:
            if e[0] == 'L':
                dx, dy = e[1] - x, e[2] - y
                if dx == 0 and dy == 0:
                    continue
                n = max(sbits(dx, dy), 2); bw.ub(1, 1); bw.ub(1, 1); bw.ub(4, n - 2)
                if dx and dy:
                    bw.ub(1, 1); bw.sb(n, dx); bw.sb(n, dy)
                elif dx == 0:
                    bw.ub(1, 0); bw.ub(1, 1); bw.sb(n, dy)
                else:
                    bw.ub(1, 0); bw.ub(1, 0); bw.sb(n, dx)
                x, y = e[1], e[2]
            else:
                cdx, cdy, adx, ady = e[1] - x, e[2] - y, e[3] - e[1], e[4] - e[2]
                n = max(sbits(cdx, cdy, adx, ady), 2); bw.ub(1, 1); bw.ub(1, 0); bw.ub(4, n - 2)
                for v in (cdx, cdy, adx, ady): bw.sb(n, v)
                x, y = e[3], e[4]
    bw.ub(1, 0); bw.ub(5, 0)
    return bw.bytes()


def points(p):
    pts = [p['start']]
    for e in p['edges']:
        pts += [(e[1], e[2])] + ([(e[3], e[4])] if e[0] == 'Q' else [])
    return pts


def bbox(paths):
    pts = [q for p in paths for q in points(p)]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    return min(xs), min(ys), max(xs), max(ys)


def move(paths, dx, dy):
    out = []
    for p in paths:
        e2 = [('L', e[1] + dx, e[2] + dy) if e[0] == 'L' else ('Q', e[1] + dx, e[2] + dy, e[3] + dx, e[4] + dy) for e in p['edges']]
        out.append({'fill': p['fill'], 'start': (p['start'][0] + dx, p['start'][1] + dy), 'edges': e2})
    return out


def area(p):
    pts = [p['start']] + [(e[-2], e[-1]) for e in p['edges']]
    return sum(pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1] for i in range(len(pts) - 1)) / 2


def contours(paths):
    """Bir moveTo-dan o birine qeder bir kontur. Doymus konturlari bbox ile qaytarir."""
    return [(bbox([p]), p) for p in paths]


def extra_parts(full, base):
    """full gliffinde olub base-de olmayan konturlar (aksent)."""
    bset = {(p['start'], tuple(p['edges'])) for p in base}
    rest = [p for p in full if (p['start'], tuple(p['edges'])) not in bset]
    if len(rest) == len(full):  # eyni deyil: bbox-a gore ayir
        bx0, by0, bx1, by1 = bbox(base)
        rest = [p for p in full if bbox([p])[3] < by0 + (by1 - by0) * 0.05 or bbox([p])[1] > by1 - (by1 - by0) * 0.05]
    return rest


def merged_tail(full, base):
    """ç tek konturdursa (c + qarmaq birlesib), qarmaq hissesini ayrica qapali kontur kimi cixar."""
    fc = max(full, key=lambda p: bbox([p])[3])
    floor = bbox(base)[3]  # c-nin alt serhedi; qarmaq bundan asagidadir
    fe = fc['edges']; n = len(fe)
    below = [e[-1] > floor for e in fe]  # kenarin son noqtesi c-den asagidadir
    if all(below) or not any(below):
        return []
    # dovri ardicilliqda en uzun 'asagida' zenciri tap
    best = (0, 0)
    for s in range(n):
        if below[s] and not below[s - 1]:
            k = 0
            while k < n and below[(s + k) % n]:
                k += 1
            best = max(best, (k, s))
    k, s = best
    run = [fe[(s + i) % n] for i in range(k)]
    # zencirden sonraki kenar yeniden yuxari qalxir; onu da daxil et ki, boyun tam olsun
    run.append(fe[(s + k) % n])
    prev = fe[s - 1] if s > 0 else None
    start = (prev[-2], prev[-1]) if prev else fc['start']
    end = (run[-1][-2], run[-1][-1])
    p = {'fill': fc['fill'], 'start': start, 'edges': run + ([('L', *start)] if end != start else [])}
    return [p]


def is_placeholder(f, idx, ch):
    """Glif 'tapilmayan simvol' qutusudurmu (meselen Prohibition-da č == Ż)."""
    s = f['shapes'][idx[ord(ch)]]
    return sum(1 for x in f['shapes'] if x == s) > 3


def breve(x0, y0, x1, y1, thick, fill, orient):
    """Qovs konturu: bbox (x0,y0)-(x1,y1), yuxari y0, asagi y1 (SWF-de y asagi musbet)."""
    xm = (x0 + x1) // 2
    yc_out = 2 * y1 - y0
    yc_in = 2 * (y1 - thick) - y0
    t = thick
    p = {'fill': fill, 'start': (x0, y0), 'edges': [
        ('Q', xm, yc_out, x1, y0), ('L', x1 - t, y0), ('Q', xm, yc_in, x0 + t, y0), ('L', x0, y0)]}
    if (area(p) > 0) != (orient > 0):
        p = reverse(p)
    return p


def reverse(p):
    pts = [p['start']]; segs = []
    for e in p['edges']:
        segs.append(e); pts.append((e[-2], e[-1]))
    edges = []
    for i in range(len(segs) - 1, -1, -1):
        e = segs[i]; to = pts[i]
        edges.append(('L', *to) if e[0] == 'L' else ('Q', e[1], e[2], *to))
    return {'fill': p['fill'], 'start': pts[-1], 'edges': edges}


# ------------------------------------------------------------------ DefineFont3
def parse_font3(d):
    f = {}
    f['id'], f['flags'], f['lang'], nl = struct.unpack_from('<HBBB', d, 0)
    f['name'] = d[5:5 + nl]
    o = 5 + nl
    assert f['flags'] & 0x08 and f['flags'] & 0x04, 'WideOffsets+WideCodes gozlenilir'
    f['layout'] = bool(f['flags'] & 0x80)
    ng = struct.unpack_from('<H', d, o)[0]; o += 2
    tbl = o
    offs = list(struct.unpack_from(f'<{ng}I', d, o)); o += 4 * ng
    code_off = struct.unpack_from('<I', d, o)[0]
    f['shapes'] = [d[tbl + offs[i]: tbl + (offs[i + 1] if i + 1 < ng else code_off)] for i in range(ng)]
    o = tbl + code_off
    f['codes'] = list(struct.unpack_from(f'<{ng}H', d, o)); o += 2 * ng
    if not f['layout']:
        f['adv'] = [0] * ng; f['bounds'] = [(0, 0, 0, 0)] * ng; f['kern'] = []
        assert o == len(d), (o, len(d))
        return f
    f['ascent'], f['descent'], f['leading'] = struct.unpack_from('<HHh', d, o); o += 6
    f['adv'] = list(struct.unpack_from(f'<{ng}h', d, o)); o += 2 * ng
    f['bounds'] = []
    for _ in range(ng):
        br = BitReader(d, o); n = br.ub(5)
        r = (br.sb(n), br.sb(n), br.sb(n), br.sb(n)); br.align(); o = br.byte
        f['bounds'].append(r)  # xmin, xmax, ymin, ymax
    kc = struct.unpack_from('<H', d, o)[0]; o += 2
    f['kern'] = [struct.unpack_from('<HHh', d, o + 6 * i) for i in range(kc)]; o += 6 * kc
    assert o == len(d), (o, len(d))
    return f


def build_font3(f):
    ng = len(f['codes'])
    head = struct.pack('<HBBB', f['id'], f['flags'], f['lang'], len(f['name'])) + f['name'] + struct.pack('<H', ng)
    offs, cur = [], 4 * ng + 4
    for s in f['shapes']:
        offs.append(cur); cur += len(s)
    body = struct.pack(f'<{ng}I', *offs) + struct.pack('<I', cur) + b''.join(f['shapes'])
    body += struct.pack(f'<{ng}H', *f['codes'])
    if not f['layout']:
        return head + body
    body += struct.pack('<HHh', f['ascent'], f['descent'], f['leading']) + struct.pack(f'<{ng}h', *f['adv'])
    for r in f['bounds']:
        bw = BitWriter(); n = sbits(*r); bw.ub(5, n)
        for v in r: bw.sb(n, v)
        body += bw.bytes()
    body += struct.pack('<H', len(f['kern'])) + b''.join(struct.pack('<HHh', *k) for k in f['kern'])
    return head + body


def add_turkish(f, log):
    """Catisan herfleri elave edir. Her qrup ayrica cehd edilir; ugursuz qrup loga yazilir."""
    want = [c for c in 'ıİşŞğĞ' if ord(c) not in f['codes']]
    if not want:
        return []
    try:
        return _add_turkish(f, log, want)
    except (KeyError, ValueError, IndexError) as e:
        log.append(f'turk herfleri elave olunmadi: {e!r}')
        return []


def set_glyph(f, code, src_code, kern_from=None):
    """code glifini src_code glifinin kopyasi et (varsa uzerine yaz)."""
    idx = {c: i for i, c in enumerate(f['codes'])}
    si = idx[src_code]
    shape, adv, bnd = f['shapes'][si], f['adv'][si], f['bounds'][si]
    kf = src_code if kern_from is None else kern_from
    f['kern'] = [k for k in f['kern'] if code not in (k[0], k[1])]
    f['kern'] += [(code if a == kf else a, code if b == kf else b, v) for a, b, v in list(f['kern']) if kf in (a, b)]
    if code in idx:
        i = idx[code]; f['shapes'][i], f['adv'][i], f['bounds'][i] = shape, adv, bnd
    else:
        f['codes'].append(code); f['shapes'].append(shape); f['adv'].append(adv); f['bounds'].append(bnd)
        order = sorted(range(len(f['codes'])), key=lambda i: f['codes'][i])
        for k in ('codes', 'shapes', 'adv', 'bounds'):
            f[k] = [f[k][i] for i in order]


def add_cyr_i(f, log):
    """Turk i-si ucun: і (U+0456) = i, І (U+0406) = İ.
    Oyun toUpperCase() ile 'i'-ni 'I' edir; metnde і islenir, onun boyuk formasi І ise İ kimi cekilir.
    Yalniz boyuk herfli sriftde (i == I) і da İ kimi cekilir."""
    codes = set(f['codes'])
    if not {0x69, 0x49, 0x130} <= codes:
        return False
    idx = {c: i for i, c in enumerate(f['codes'])}
    caps = f['shapes'][idx[0x69]] == f['shapes'][idx[0x49]]
    set_glyph(f, 0x456, 0x130 if caps else 0x69, kern_from=0x69)
    set_glyph(f, 0x406, 0x130, kern_from=0x49)
    if caps:
        log.append('boyuk herfli sriftdir: і = İ')
    return True


def _add_turkish(f, log, want):
    idx = {c: i for i, c in enumerate(f['codes'])}
    G = lambda ch: parse_shape(f['shapes'][idx[ord(ch)]])
    new = {}  # code -> (paths, base_char)

    # ı : i - noqte
    ip = G('i')
    if len(ip) > 1:
        top = min(ip, key=lambda p: bbox([p])[1])
        new['ı'] = ([p for p in ip if p is not top], 'i')
        dot_l = [top]
    else:
        log.append('i tek konturdur, ı = i'); new['ı'] = (ip, 'i'); dot_l = None

    # İ : I + noqte (Ż-den; o yoxdursa ¨-nin bir noqtesi)
    I = G('I'); bI = bbox(I)
    if not is_placeholder(f, idx, 'Ż'):
        dotZ = extra_parts(G('Ż'), G('Z')); dy = 0
    else:
        if ord('¨') in idx:
            dia = sorted(G('¨'), key=lambda p: bbox([p])[0])[:1]; src = '¨'
        else:
            dia = sorted(extra_parts(G('Ä'), G('A')), key=lambda p: bbox([p])[0])[:1]; src = 'Ä'
        dotZ = dia; bA = bbox(extra_parts(G('Â'), G('A')))
        dy = bA[1] - bbox(dia)[1]  # sapka ile eyni hundurluk
        log.append(f'İ noqtesi {src}-den goturuldu')
    bd = bbox(dotZ)
    new['İ'] = (I + move(dotZ, (bI[0] + bI[2]) // 2 - (bd[0] + bd[2]) // 2, dy), 'I')

    # ş, Ş : s/S + qarmaq. Menbe sirasi: ç/Ç-de ayrica kontur -> ç/Ç-den kesilmis -> ¸ glifi -> ş-nin qarmagi
    placed = None  # (qarmaq konturlari, s-in bbox-u) ş ucun
    for small, base, src in (('ş', 's', 'c'), ('Ş', 'S', 'C')):
        full, b0 = G({'c': 'ç', 'C': 'Ç'}[src]), G(src)
        bs, bc = bbox(G(base)), bbox(b0)
        ced = [p for p in extra_parts(full, b0) if bbox([p])[3] > bc[3]]
        if not ced:
            ced = merged_tail(full, b0)
        if ced:
            bcd = bbox(ced)
            # c-de oldugu kimi c-nin merkezine nisbeten, s-in altina toxunacaq sekilde
            off = (bcd[0] + bcd[2]) // 2 - (bc[0] + bc[2]) // 2
            dx = (bs[0] + bs[2]) // 2 + off - (bcd[0] + bcd[2]) // 2
            parts = move(ced, dx, bs[3] - bc[3])
        elif ord('¸') in idx and not is_placeholder(f, idx, '¸'):
            ced = G('¸'); bcd = bbox(ced)
            parts = move(ced, (bs[0] + bs[2]) // 2 - (bcd[0] + bcd[2]) // 2, 0)
            log.append(f'{small}: qarmaq ¸ glifinden')
        elif placed:
            pc, ps = placed; bp = bbox(pc)
            parts = move(pc, (bs[0] + bs[2]) // 2 - (ps[0] + ps[2]) // 2, bs[3] - ps[3])
            log.append(f'{small}: qarmaq ş-den')
        else:
            log.append(f'{small}: qarmaq tapilmadi'); continue
        if small == 'ş':
            placed = (parts, bs)
        new[small] = (G(base) + parts, base)

    # ğ, Ğ : g/G + qovs (karonun, o yoxdursa sapkanin yerinde ve olcusunde)
    for small, base, caron_src, caron_base in (('ğ', 'g', 'č', 'c'), ('Ğ', 'G', 'Č', 'C')):
        if is_placeholder(f, idx, caron_src):
            cs, cb = ('â', 'a') if small == 'ğ' else ('Â', 'A')
            car = extra_parts(G(cs), G(cb)); log.append(f'{small}: olcu {cs}-den')
        else:
            car = extra_parts(G(caron_src), G(caron_base))
        bb = bbox(G(base)); bk = bbox(car)
        w = bk[2] - bk[0]; h = bk[3] - bk[1]
        thick = max(int(h * 0.42), 1)
        xm = (bb[0] + bb[2]) // 2
        x0, x1 = xm - int(w * 0.42), xm + int(w * 0.42)
        orient = area(car[0])
        # karon ic-ice konturdursa xarici konturun istiqameti
        br = breve(x0, bk[1], x1, bk[3], thick, car[0]['fill'], orient)
        new[small] = (G(base) + [br], base)

    for ch, (paths, base) in sorted(new.items(), key=lambda kv: ord(kv[0])):
        c = ord(ch)
        if c in idx or ch not in want:
            continue
        b = bbox(paths); bi = idx[ord(base)]
        f['codes'].append(c); f['shapes'].append(encode_shape(paths))
        f['adv'].append(f['adv'][bi]); f['bounds'].append((b[0], b[2], b[1], b[3]))
        f['kern'] += [(c if k1 == ord(base) else k1, c if k2 == ord(base) else k2, a)
                      for k1, k2, a in list(f['kern']) if ord(base) in (k1, k2)]
    # kod cedveli artan sirada olmalidir
    order = sorted(range(len(f['codes'])), key=lambda i: f['codes'][i])
    for k in ('codes', 'shapes', 'adv', 'bounds'):
        f[k] = [f[k][i] for i in order]
    return [ch for ch in new if ch in want]


# ------------------------------------------------------------------ preview
def render(fonts, text, path, size=64):
    from PIL import Image, ImageDraw, ImageChops
    rows = []
    for f in fonts:
        idx = {c: i for i, c in enumerate(f['codes'])}
        em = 1024 * 20
        sc = size / em
        W = int(sum(f['adv'][idx[ord(c)]] for c in text if ord(c) in idx) * sc) + 20
        img = Image.new('L', (W, int(size * 1.6)), 0)
        x = 10; base = int(size * 1.15)
        for ch in text:
            if ord(ch) not in idx:
                x += size // 2; continue
            i = idx[ord(ch)]
            gm = Image.new('L', img.size, 0)
            for p in parse_shape(f['shapes'][i]):
                pts = [p['start']]; cur = p['start']
                for e in p['edges']:
                    if e[0] == 'L':
                        pts.append((e[1], e[2]))
                    else:
                        for t in [k / 8 for k in range(1, 9)]:
                            pts.append(((1 - t) ** 2 * cur[0] + 2 * (1 - t) * t * e[1] + t * t * e[3],
                                        (1 - t) ** 2 * cur[1] + 2 * (1 - t) * t * e[2] + t * t * e[4]))
                    cur = (e[-2], e[-1])
                cm = Image.new('L', img.size, 0)
                ImageDraw.Draw(cm).polygon([(x + px * sc, base + py * sc) for px, py in pts], fill=255)
                gm = ImageChops.logical_xor(gm.convert('1'), cm.convert('1')).convert('L')
            img = ImageChops.lighter(img, gm)
            x += f['adv'][i] * sc
        rows.append(img)
    W = max(r.width for r in rows); H = sum(r.height for r in rows)
    out = Image.new('L', (W, H), 0); y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.height
    out.save(path)


# ------------------------------------------------------------------ main
import re


def patch_gfx(swf, label, fonts_out):
    """Bir GFX faylindaki butun DefineFont3 sriftlerini yamaqla. (yeni_swf, deyisdi) qaytarir."""
    _, tl = gf.tags(swf)
    out = bytearray(swf[:tl[0][3]]); changed = False
    for code, o, ln, ho in tl:
        if code == 75:
            d = swf[o:o + ln]
            try:
                f = parse_font3(d)
            except AssertionError:
                fl = d[2]; nl = d[4]
                print(f"  {label} {d[5:5 + nl].split(b'\0')[0].decode('latin1')}: format desteklenmir (flags={fl:08b}), toxunulmadi")
                out += swf[ho:o + ln]; continue
            if not f['codes']:
                out += swf[ho:o + ln]; continue
            assert build_font3(parse_font3(d)) == d, 'font3 round-trip ugursuz'
            log = []
            added = add_turkish(f, log)
            cyr = add_cyr_i(f, log)
            name = f['name'].split(b'\0')[0].decode('latin1')
            if added or cyr:
                data = build_font3(f); fonts_out.append(f); changed = True
                out += struct.pack('<HI', (75 << 6) | 0x3F, len(data)) + data
                print(f"  {label} {name}: +{''.join(added)}{' +і/І' if cyr else ''} -> {len(f['codes'])} glif")
            else:
                out += swf[ho:o + ln]
                print(f"  {label} {name}: deyisiklik yoxdur ({len(f['codes'])} glif)")
            for l in log:
                print('     qeyd:', l)
        else:
            out += swf[ho:o + ln]
    struct.pack_into('<I', out, 4, len(out))
    return bytes(out), changed


def patch(src, dst, preview=None, level=7):
    orig, raw, blocks = m.sds_read(src)
    out = bytearray(); o = 0; fonts = []; total_slot = 0
    while o < len(raw):
        size = struct.unpack_from('<I', raw, o + 4)[0]
        r = raw[o:o + size]; o += size
        g = r.find(b'GFX', 0, 400)
        if g < 4 or struct.unpack_from('<I', r, g - 4)[0] != len(r) - g:
            out += r; continue
        nm = re.search(rb'/gui/[A-Za-z0-9_]+\.gfxz?', r)
        swf, changed = patch_gfx(r[g:], nm.group().decode() if nm else '?', fonts)
        if not changed:
            out += r; continue
        nr = bytearray(r[:g]) + swf
        delta = len(nr) - len(r)
        struct.pack_into('<I', nr, g - 4, len(swf))   # resursdaki gfx olcusu
        struct.pack_into('<I', nr, 4, len(nr))        # resurs olcusu
        slot = struct.unpack_from('<I', nr, 18)[0]
        if slot:
            struct.pack_into('<I', nr, 18, slot + delta); total_slot += delta
        out += nr
    hdr = bytearray(orig)
    s0 = struct.unpack_from('<I', hdr, 0x1C)[0]
    if s0 and total_slot:
        struct.pack_into('<I', hdr, 0x1C, s0 + total_slot)
    m.sds_write(bytes(hdr), bytes(out), blocks, dst, level)
    if preview and fonts:
        render(fonts, 'ığüşöçİĞÜŞÖÇ іІ Başlamak için ŞİMDİ Hikâye sıradan', preview)
    return fonts


if __name__ == '__main__':
    a = sys.argv[1:]
    lvl = 7
    if '--fast' in a:
        a.remove('--fast'); lvl = 4
    patch(a[0], a[1], a[2] if len(a) > 2 else None, lvl)
