"""Mafia: Definitive Edition Türkçe yamasını oyunun kendi dosyalarından derler.

  python tools/build.py "<oyun klasörü>" [çıktı klasörü] [--orig <orijinal dosyaların klasörü>]

Gerekenler: Python 3.10+ (Windows), oyunun orijinal (İngilizce) dosyaları.
Oodle (oo2core_8_win64.dll) oyun klasöründen kullanılır; repoda dağıtılmaz.
Çıktı: <çıktı>/sds_retail/... altında 4 dosya; bunlar oyun klasörüne kopyalanır.
"""
import hashlib, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Yamanın hazırlandığı oyun sürümündeki orijinal dosyalar (SHA-256).
FILES = {
    'sds_retail/string_tables/stringtable_en.sds': 'F925075C3A99ADBC170C936D17720F4D4E038D95EECB7383CEA5F6C35F72992A',
    'sds_retail/gui/fonts_en_pc_gui.sds': 'BE43C33D611E4C15D80C32575E615CD1F3CF026463F6099B336BEE27FCAB67C3',
    'sds_retail/gui/shared_gui.sds': '95F521782B29667081C360BDC1E164BE2EE7F3BD6959D21DD28FA83EBDD06ABA',
    'sds_retail/gui/ingame_gui.sds': '925850C21E64E9E738C07573C09317E20705BDCD8502DD65BFD3F166F25A1275',
}
BACKUP = '_tr_yama_yedek'  # Kur.ps1 orijinalleri buraya yedekler


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest().upper()


def find_original(game, rel, extra=None):
    """Orijinal dosyayı bul: oyun klasörü, yama kuruluysa yedek klasörü, ya da --orig klasörü."""
    cands = [os.path.join(game, rel), os.path.join(game, BACKUP, rel)]
    if extra:
        cands += [os.path.join(d, f) for d, _, fs in os.walk(extra) for f in fs if f == os.path.basename(rel)]
    for p in cands:
        if os.path.isfile(p) and sha(p) == FILES[rel]:
            return p
    sys.exit(f'HATA: orijinal {rel} bulunamadı (oyun güncellenmiş olabilir).\n'
             'Steam > Özellikler > Yüklü Dosyalar > "Oyun dosyalarının bütünlüğünü doğrula" yapıp tekrar deneyin.')


def main():
    args = sys.argv[1:]
    extra = None
    if '--orig' in args:
        i = args.index('--orig'); extra = args[i + 1]; del args[i:i + 2]
    if not args:
        sys.exit(__doc__)
    game = os.path.abspath(args[0])
    out = os.path.abspath(args[1] if len(args) > 1 else os.path.join(ROOT, 'dist'))
    if not os.path.isfile(os.path.join(game, 'oo2core_8_win64.dll')):
        sys.exit(f'HATA: {game} içinde oo2core_8_win64.dll yok; oyun klasörünü verin.')
    os.environ['MAFIA_DE_DIR'] = game
    sys.path.insert(0, HERE)
    import mafia_stbl as m, batches as b, font_patch as fp

    src = {rel: find_original(game, rel, extra) for rel in FILES}
    dst = {rel: os.path.join(out, rel.replace('/', os.sep)) for rel in FILES}
    for p in dst.values():
        os.makedirs(os.path.dirname(p), exist_ok=True)

    with tempfile.TemporaryDirectory() as work:
        # 1) metinler: orijinal tablo -> benzersiz metin listesi -> ceviri/*.json ile birleştir
        b.SRC = os.path.join(work, 'stringtable_en.csv')
        b.BDIR = os.path.join(work, 'batches')
        b.INDEX = os.path.join(b.BDIR, 'index.json')
        b.TDIR = os.path.join(ROOT, 'ceviri')
        b.OUT = os.path.join(work, 'stringtable_tr.csv')
        stbl = 'sds_retail/string_tables/stringtable_en.sds'
        m.cmd_export(src[stbl], b.SRC)
        b.split()
        b.merge()
        m.cmd_import(src[stbl], b.OUT, dst[stbl])

    # 2) yazı tipleri: ı İ ş Ş ğ Ğ ve Türk i-si için і/І glifleri
    for rel, lvl in (('sds_retail/gui/fonts_en_pc_gui.sds', 7),
                     ('sds_retail/gui/shared_gui.sds', 4),
                     ('sds_retail/gui/ingame_gui.sds', 4)):
        print('yazı tipi:', rel)
        fp.patch(src[rel], dst[rel], None, lvl)

    print('\nTAMAM ->', out)
    for rel, p in dst.items():
        print(f'  {sha(p)}  {rel}')


if __name__ == '__main__':
    main()
