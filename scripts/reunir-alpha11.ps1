param([string]$Pasta = ".")
$ErrorActionPreference = "Stop"
$dir = (Resolve-Path -LiteralPath $Pasta).Path
$nome = 'annios-lite-0.1-alpha11-amd64.iso'
$partes = @(
    @{ Nome = "$nome.part-000"; Bytes = 1800000000; Hash = '62dbf16ae27de271bfa2ebf548f56a5968961a9c896c9332571ce405f5b886ce' },
    @{ Nome = "$nome.part-001"; Bytes = 464924160; Hash = 'd03ee74f8479eb37f95deda26f446f5ce33e09fffa6ba633ccb333426dc2bd1c' }
)
foreach ($p in $partes) {
    $arq = Join-Path $dir $p.Nome
    if ((Get-Item -LiteralPath $arq).Length -ne $p.Bytes) { throw "Tamanho incorreto: $arq" }
    if ((Get-FileHash -LiteralPath $arq -Algorithm SHA256).Hash.ToLowerInvariant() -ne $p.Hash) { throw "SHA-256 incorreto: $arq" }
    Write-Host "OK: $($p.Nome)"
}
$saida = Join-Path $dir $nome
if (Test-Path -LiteralPath $saida) { throw "A ISO ja existe. Nao sera sobrescrita." }
$tmp = "$saida.partial"
$stream = [IO.File]::Open($tmp,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write)
try {
    foreach ($p in $partes) {
        $in = [IO.File]::OpenRead((Join-Path $dir $p.Nome))
        try { $in.CopyTo($stream) } finally { $in.Dispose() }
    }
} finally { $stream.Dispose() }
if ((Get-Item -LiteralPath $tmp).Length -ne 2264924160) { throw "Tamanho final incorreto. Arquivo .partial preservado." }
$hash = (Get-FileHash -LiteralPath $tmp -Algorithm SHA256).Hash.ToLowerInvariant()
$check = Join-Path $dir "SHA256SUMS"
if (Test-Path -LiteralPath $check) {
    $line = Get-Content -LiteralPath $check | Where-Object { $_ -match '^[0-9a-fA-F]{64}\s+\*?annios-lite-0\.1-alpha11-amd64\.iso$' } | Select-Object -First 1
    if (-not $line -or $line.Substring(0,64).ToLowerInvariant() -ne $hash) { throw "Checksum final divergente." }
} else { Write-Warning "SHA256SUMS ausente. As duas partes oficiais foram verificadas; compare tambem o hash final." }
Move-Item -LiteralPath $tmp -Destination $saida
Write-Host "ISO: $saida"
Write-Host "SHA256: $hash"
