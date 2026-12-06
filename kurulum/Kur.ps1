# Mafia: Definitive Edition - Türkçe yama kurulumu
# Orijinal dosyaları <oyun>\_tr_yama_yedek klasörüne yedekler, yamalı dosyaları kopyalar.
param([string]$Oyun)
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$files = @{
    'sds_retail\string_tables\stringtable_en.sds' = 'F925075C3A99ADBC170C936D17720F4D4E038D95EECB7383CEA5F6C35F72992A'
    'sds_retail\gui\fonts_en_pc_gui.sds'          = 'BE43C33D611E4C15D80C32575E615CD1F3CF026463F6099B336BEE27FCAB67C3'
    'sds_retail\gui\shared_gui.sds'               = '95F521782B29667081C360BDC1E164BE2EE7F3BD6959D21DD28FA83EBDD06ABA'
    'sds_retail\gui\ingame_gui.sds'               = '925850C21E64E9E738C07573C09317E20705BDCD8502DD65BFD3F166F25A1275'
}

function Find-Game {
    if ($Oyun) { return $Oyun }
    # Kur.bat oyun klasörüne konduysa
    $p = Split-Path $here -Parent
    foreach ($c in @($here, $p)) { if (Test-Path "$c\mafiadefinitiveedition.exe") { return $c } }
    # Steam kütüphaneleri
    $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath
    if ($steam) {
        $libs = @($steam)
        $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
        if (Test-Path $vdf) {
            $libs += Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"' | ForEach-Object { $_.Matches[0].Groups[1].Value -replace '\\\\', '\' }
        }
        foreach ($l in $libs) {
            $c = Join-Path $l 'steamapps\common\Mafia Definitive Edition'
            if (Test-Path "$c\mafiadefinitiveedition.exe") { return $c }
        }
    }
    return $null
}

$game = Find-Game
if (-not $game -or -not (Test-Path "$game\sds_retail")) {
    Write-Host 'Oyun klasörü bulunamadı. Kur.bat dosyasını yamanın bütün dosyalarıyla birlikte' -ForegroundColor Red
    Write-Host 'oyun klasörüne (mafiadefinitiveedition.exe yanına) kopyalayıp tekrar çalıştırın.' -ForegroundColor Red
    exit 1
}
Write-Host "Oyun klasörü: $game"
$yedek = Join-Path $game '_tr_yama_yedek'

foreach ($rel in $files.Keys) {
    $dst = Join-Path $game $rel
    $bak = Join-Path $yedek $rel
    $h = (Get-FileHash $dst -Algorithm SHA256).Hash
    if ($h -eq $files[$rel]) {
        New-Item -ItemType Directory -Force (Split-Path $bak) | Out-Null
        Copy-Item $dst $bak -Force
    } elseif ($h -ne (Get-FileHash (Join-Path $here "dosyalar\$rel") -Algorithm SHA256).Hash) {
        Write-Host "UYARI: $rel bu yamanın hazırlandığı sürümle aynı değil." -ForegroundColor Yellow
        Write-Host 'Oyun güncellenmiş olabilir; yama bu durumda oyunu bozabilir. Kurulum durduruldu.' -ForegroundColor Yellow
        Write-Host 'Önce Steam > Mafia: DE > Özellikler > Yüklü Dosyalar > "Bütünlüğü doğrula" yapın,' -ForegroundColor Yellow
        Write-Host 'sonra yamanın yeni sürümü var mı kontrol edin.' -ForegroundColor Yellow
        exit 1
    }
}
foreach ($rel in $files.Keys) {
    Copy-Item (Join-Path $here "dosyalar\$rel") (Join-Path $game $rel) -Force
}
Write-Host ''
Write-Host 'Türkçe yama kuruldu!' -ForegroundColor Green
Write-Host 'Oyunda dil Ayarlar > Dil bölümünden English (İngilizce) olarak kalmalı; yama İngilizcenin yerine geçer.'
Write-Host "Kaldırmak için: Kaldir.bat (yedek: $yedek)"
