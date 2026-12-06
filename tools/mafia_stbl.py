"""Mafia: Definitive Edition - stringtable SDS aleti.

  python mafia_stbl.py export <stringtable.sds> <out.csv>
  python mafia_stbl.py import <stringtable.sds> <in.csv> <out.sds>

CSV sutunlari: group, id, english, turkish  (turkish bosdursa english saxlanilir)
"""
import csv, ctypes, os, struct, sys

GAME = os.environ.get('MAFIA_DE_DIR') or os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
_oodle = ctypes.WinDLL(os.path.join(GAME, 'oo2core_8_win64.dll'))
_dec = _oodle.OodleLZ_Decompress
_dec.restype = ctypes.c_int64
_dec.argtypes = [ctypes.c_char_p, ctypes.c_int64, ctypes.c_char_p, ctypes.c_int64] + [ctypes.c_int] * 3 + [ctypes.c_void_p] * 6 + [ctypes.c_int]
_cmp = _oodle.OodleLZ_Compress
_cmp.restype = ctypes.c_int64
_cmp.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int64, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int64]

BLOCK_START = 0x6C  # 'UEzl'


# ---------------------------------------------------------------- SDS layer
def fnv1_32(b):
    h = 0x811C9DC5
    for c in b:
        h = ((h * 0x01000193) & 0xFFFFFFFF) ^ c
    return h


def block_start(d):
    return struct.unpack_from('<I', d, 0x14)[0]  # 'UEzl' blok cedvelinin ofseti


def sds_read(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'SDS\0' and struct.unpack_from('<I', d, 4)[0] == 20, 'SDS v20 deyil'
    assert d[block_start(d):block_start(d) + 4] == b'UEzl'
    o = block_start(d) + 4 + 5
    raw = bytearray()
    blocks = []
    while True:
        size, comp = struct.unpack_from('<IB', d, o); o += 5
        if size == 0:
            break
        blk = d[o:o + size]; o += size
        if not comp:
            raw += blk; blocks.append(None); continue
        usize, hsize = struct.unpack_from('<II', blk, 0)
        csize = struct.unpack_from('<I', blk, 16)[0]
        src = blk[hsize:hsize + csize]
        buf = ctypes.create_string_buffer(usize)
        n = _dec(src, len(src), buf, usize, 1, 0, 0, None, None, None, None, None, None, 3)
        if n != usize:
            raise RuntimeError('Oodle acma xetasi')
        raw += buf.raw
        blocks.append(blk[:hsize])
    return d, bytes(raw), blocks


def sds_write(orig, raw, blocks, path, level=7):
    """Raw axini 0x10000-liq bloklara bolub Kraken ile sixir, orijinal header-i saxlayir."""
    template = next(b for b in blocks if b is not None)
    assert struct.unpack_from('<I', orig, 0x18)[0] == 0, 'XML cedveli olan SDS desteklenmir'
    out = bytearray(orig[:block_start(orig) + 4 + 5])
    struct.pack_into('<I', out, 0x44, fnv1_32(out[0x10:0x44]))  # header yoxlama hash-i
    for i in range(0, len(raw), 0x10000):
        chunk = raw[i:i + 0x10000]
        dst = ctypes.create_string_buffer(len(chunk) + 0x10000)
        n = _cmp(8, chunk, len(chunk), dst, level, None, None, None, None, 0)  # 8=Kraken, 7=Optimal3, 4=Normal
        if n <= 0:
            raise RuntimeError('Oodle sixma xetasi')
        hdr = bytearray(template)
        struct.pack_into('<I', hdr, 0, len(chunk))
        struct.pack_into('<I', hdr, 12, len(chunk))  # blok basligindaki ikinci olcu (son blokda real olcu)
        struct.pack_into('<I', hdr, 16, n)
        body = bytes(hdr) + dst.raw[:n]
        out += struct.pack('<IB', len(body), 1) + body
    out += struct.pack('<IB', 0, 0)
    open(path, 'wb').write(out)


# ----------------------------------------------------------- resource layer
RES_HDR = 34  # typeId u32, size u32, ver u16, hash u64, 4x u32 ram/vram
STBL_TYPE = bytes.fromhex('d3e1a3e829ef425e')  # XBin StringTable tip hash-i


def resources(raw):
    o, res = 0, []
    while o < len(raw):
        size = struct.unpack_from('<I', raw, o + 4)[0]
        res.append(bytearray(raw[o:o + size])); o += size
    return res


def res_name(r):
    # sonda: ... u32 len + ad
    i = r.rfind(b'/xbin/')
    return r[i:].decode()


def parse_table(r):
    """r: bir resurs. Qaytarir: (payload_off, xbin_size, entries[(hash, text)]) ve ya None."""
    p = RES_HDR + 16  # SystemObjectDatabase: u64, u32, u32 xbin_size
    xsize = struct.unpack_from('<I', r, RES_HDR + 12)[0]
    arr = p + 0x14
    if r[p:p + 8] != STBL_TYPE or arr + 12 > len(r):
        return None
    rel, cnt, cap = struct.unpack_from('<III', r, arr)
    if cnt != cap or arr + rel + cnt * 16 > len(r) or cnt == 0:
        return None
    ents = []
    for k in range(cnt):
        e = arr + rel + k * 16
        h, off = struct.unpack_from('<QI', r, e)
        t = e + 8 + off
        end = r.index(b'\0', t)
        ents.append((h, r[t:end].decode('utf-8')))
    return p, xsize, arr + rel, ents


def rebuild_table(r, texts):
    """texts: yeni metnler siyahisi (entry sirasi ile). Yeni resurs bytes qaytarir."""
    p, xsize, estart, ents = parse_table(r)
    cnt = len(ents)
    pool_start = estart + cnt * 16
    trailer = r[p + xsize:]
    head = bytearray(r[:pool_start])
    pool = bytearray(); seen = {}
    for k, t in enumerate(texts):
        b = t.encode('utf-8')
        if b not in seen:
            seen[b] = len(pool); pool += b + b'\0'
        e = estart + k * 16
        struct.pack_into('<I', head, e + 8, pool_start + seen[b] - (e + 8))
    new = head + pool + trailer
    new_x = pool_start + len(pool) - p
    struct.pack_into('<I', new, 4, len(new))          # resurs olcusu
    old_slot = struct.unpack_from('<I', r, 18)[0]
    struct.pack_into('<I', new, 18, old_slot + new_x - xsize)  # slotRam (orijinal ferq saxlanilir)
    struct.pack_into('<I', new, RES_HDR + 12, new_x)  # xbin olcusu
    return bytes(new)


# ---------------------------------------------------------------- Turk i-si
import re as _re
# toxunulmayacaq hisseler: tus/yer tutucular, teqler, deyisenler
_PROTECT = _re.compile(r'#[A-Za-z0-9_]+#|%[0-9]*[a-zA-Z]|</?[A-Za-z0-9]+[^>]*>|\$[A-Za-z0-9_]+|\{[^}]*\}|\[[A-Z_0-9]+\]')
CYR_I = 'і'  # і : sriftde i kimi, boyuk formasi І ise İ kimi cekilir


def turkish_i(s):
    """Oyun metni toUpperCase() ile boyudur (i -> I). Kiril і -> І olur, sriftde İ kimi cekilir."""
    out, last = [], 0
    for mt in _PROTECT.finditer(s):
        out.append(s[last:mt.start()].replace('i', CYR_I)); out.append(mt.group()); last = mt.end()
    out.append(s[last:].replace('i', CYR_I))
    return ''.join(out)


# ---------------------------------------------------------------- commands
def cmd_export(sds, out_csv):
    _, raw, _ = sds_read(sds)
    n = 0
    with open(out_csv, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['group', 'id', 'english', 'turkish'])
        for r in resources(raw):
            t = parse_table(r)
            if not t:
                continue
            g = res_name(r).split('/')[-1].replace('.xbin', '')
            for h, s in t[3]:
                w.writerow([g, f'{h:016X}', s, '']); n += 1
    print(f'{n} setir yazildi -> {out_csv}')


def cmd_import(sds, in_csv, out_sds):
    orig, raw, blocks = sds_read(sds)
    tr = {}
    with open(in_csv, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            if row.get('turkish', ''):  # " " de qebul olunur (bos prefiks ucun)
                tr[(row['group'], row['id'], row['english'].replace('\r\n', '\n'))] = row['turkish'].replace('\r\n', '\n')
    out = bytearray(); used = 0
    for r in resources(raw):
        t = parse_table(r)
        if not t:
            out += r; continue
        g = res_name(r).split('/')[-1].replace('.xbin', '')
        texts = []
        for h, s in t[3]:
            v = tr.get((g, f'{h:016X}', s.replace('\r\n', '\n')))  # eyni ID-li ferqli metnler var
            if v is not None:
                used += 1
                if '\r\n' in s:  # orijinal setir sonlarini saxla
                    v = v.replace('\n', '\r\n')
                if v != s:  # yalniz tercume olunmus metnlerde
                    v = turkish_i(v)
            texts.append(s if v is None else v)
        out += rebuild_table(r, texts)
    hdr = bytearray(orig)
    # header-deki slotRam = umumi raw olcusu - resurs header-leri (orijinala gore ferq saxlanilir)
    old_slot = struct.unpack_from('<I', orig, 0x1C)[0]
    struct.pack_into('<I', hdr, 0x1C, old_slot + len(out) - len(raw))
    sds_write(bytes(hdr), bytes(out), blocks, out_sds)
    print(f'{used} tercume tetbiq olundu, raw {len(raw)} -> {len(out)} -> {out_sds}')


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'export':
        cmd_export(sys.argv[2], sys.argv[3])
    elif c == 'import':
        cmd_import(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print(__doc__)
