# Mafia: Definitive Edition - Türkçe yamayı kaldırır (orijinal İngilizce dosyaları geri yükler).
param([string]$Oyun)
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
if (-not $Oyun) {
    foreach ($c in @($here, (Split-Path $here -Parent))) { if (Test-Path "$c\mafiadefinitiveedition.exe") { $Oyun = $c } }
}
if (-not $Oyun) {
    $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath
    $libs = @($steam)
    $vdf = Join-Path "$steam" 'steamapps\libraryfolders.vdf'
    if (Test-Path $vdf) { $libs += Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"' | ForEach-Object { $_.Matches[0].Groups[1].Value -replace '\\\\', '\' } }
    foreach ($l in $libs) { $c = Join-Path "$l" 'steamapps\common\Mafia Definitive Edition'; if (Test-Path "$c\mafiadefinitiveedition.exe") { $Oyun = $c } }
}
$yedek = Join-Path "$Oyun" '_tr_yama_yedek'
if (-not $Oyun -or -not (Test-Path $yedek)) {
    Write-Host 'Yedek bulunamadı. Steam > Mafia: DE > Özellikler > Yüklü Dosyalar >' -ForegroundColor Yellow
    Write-Host '"Oyun dosyalarının bütünlüğünü doğrula" ile orijinal dosyalar geri yüklenebilir.' -ForegroundColor Yellow
    exit 1
}
Get-ChildItem $yedek -Recurse -File | ForEach-Object {
    $rel = $_.FullName.Substring($yedek.Length + 1)
    Copy-Item $_.FullName (Join-Path $Oyun $rel) -Force
    Write-Host "geri yüklendi: $rel"
}
Remove-Item $yedek -Recurse -Force
Write-Host 'Türkçe yama kaldırıldı, oyun İngilizceye döndü.' -ForegroundColor Green
