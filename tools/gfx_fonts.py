"""GFx (Scaleform) icindeki sriftleri ve onlarin simvol cedvelini goster.

  python gfx_fonts.py <fonts.raw> [yoxlanacaq simvollar]
"""
import struct, sys, zlib

TAGNAMES = {10: 'DefineFont', 48: 'DefineFont2', 75: 'DefineFont3', 73: 'DefineFontAlignZones',
            88: 'DefineFontName', 13: 'DefineFontInfo', 62: 'DefineFontInfo2', 1005: 'DefineCompactedFont',
            1006: 'DefineGlyphs?', 56: 'ExportAssets', 76: 'SymbolClass', 1000: 'ExporterInfo',
            1009: 'FontTextureInfo', 1002: 'DefineExternalImage', 0: 'End', 1: 'ShowFrame', 9: 'SetBackgroundColor',
            69: 'FileAttributes', 77: 'Metadata', 82: 'DoABC'}


def find_gfx(raw):
    for magic in (b'GFX', b'CFX', b'FWS', b'CWS'):
        i = raw.find(magic)
        if 0 <= i < 1000:
            return i
    raise ValueError('GFX tapilmadi')


def tags(swf):
    """swf: 'GFX' ile baslayan bytes. (code, data_offset, length, header_offset) qaytarir."""
    if swf[:3] == b'CFX':
        swf = swf[:8] + zlib.decompress(swf[8:])
    nbits = swf[8] >> 3
    rect_bytes = (5 + 4 * nbits + 7) // 8
    o = 8 + rect_bytes + 4
    out = []
    while o < len(swf):
        h = struct.unpack_from('<H', swf, o)
        code, ln = h[0] >> 6, h[0] & 0x3F
        ho = o; o += 2
        if ln == 0x3F:
            ln = struct.unpack_from('<I', swf, o)[0]; o += 4
        out.append((code, o, ln, ho))
        o += ln
        if code == 0:
            break
    return swf, out


def font3_info(d):
    """DefineFont2/3 data-sindan (id, ad, kodlar)."""
    fid, flags = struct.unpack_from('<HB', d, 0)
    wide_off = flags & 0x08; wide_codes = flags & 0x04
    lang = d[3]; nl = d[4]; name = d[5:5 + nl].split(b'\0')[0].decode('latin1')
    o = 5 + nl
    ng = struct.unpack_from('<H', d, o)[0]; o += 2
    if ng == 0:
        return fid, name, [], flags
    offs_size = 4 if wide_off else 2
    offs = [struct.unpack_from('<I' if wide_off else '<H', d, o + i * offs_size)[0] for i in range(ng)]
    code_off = struct.unpack_from('<I' if wide_off else '<H', d, o + ng * offs_size)[0]
    co = o + code_off
    codes = [struct.unpack_from('<H', d, co + i * 2)[0] if wide_codes else d[co + i] for i in range(ng)]
    return fid, name, codes, flags


if __name__ == '__main__':
    raw = open(sys.argv[1], 'rb').read()
    want = sys.argv[2] if len(sys.argv) > 2 else 'ğĞıİşŞçÇöÖüÜ'
    g = find_gfx(raw)
    swf, tl = tags(raw[g:])
    print('GFX at', hex(g), swf[:4], 'tag sayi', len(tl))
    from collections import Counter
    print(Counter(TAGNAMES.get(c, c) for c, *_ in tl))
    for code, o, ln, ho in tl:
        d = swf[o:o + ln]
        if code in (48, 75):
            fid, name, codes, flags = font3_info(d)
            has = ''.join(ch for ch in want if ord(ch) in codes)
            miss = ''.join(ch for ch in want if ord(ch) not in codes)
            print(f'  {TAGNAMES[code]} id={fid} "{name}" glyph={len(codes)} flags={flags:08b} var:{has} YOX:{miss} max=U+{max(codes) if codes else 0:04X}')
        elif code == 1005:
            print(f'  DefineCompactedFont len={ln} head={d[:40].hex(" ")}')
        elif code == 56:
            n = struct.unpack_from('<H', d, 0)[0]; o2 = 2; ex = []
            for _ in range(n):
                cid = struct.unpack_from('<H', d, o2)[0]; o2 += 2
                e = d.index(b'\0', o2); ex.append((cid, d[o2:e].decode('latin1'))); o2 = e + 1
            print('  Export', ex)
