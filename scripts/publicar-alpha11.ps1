#requires -Version 5.1
param([Parameter(Mandatory=$true)][string]$Pasta)
$ErrorActionPreference = "Stop"
$dir = (Resolve-Path -LiteralPath $Pasta).Path
$repo = "annitech-br/annios-downloads"
$tag = "lite-0.1-alpha11"
$nome = "annios-lite-0.1-alpha11-amd64.iso"
$parts = @(
    @{Name="$nome.part-000"; Size=1800000000; Hash="62dbf16ae27de271bfa2ebf548f56a5968961a9c896c9332571ce405f5b886ce"},
    @{Name="$nome.part-001"; Size=464924160; Hash="d03ee74f8479eb37f95deda26f446f5ce33e09fffa6ba633ccb333426dc2bd1c"}
)
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw "Instale GitHub CLI e execute gh auth login." }
gh auth status
if ($LASTEXITCODE -ne 0) { throw "Autenticacao GitHub necessaria." }
$metadata = gh repo view $repo --json nameWithOwner,isPrivate
if ($LASTEXITCODE -ne 0) { throw "Repositorio inacessivel." }
$meta = $metadata | ConvertFrom-Json
if ($meta.isPrivate -or $meta.nameWithOwner -ne $repo) { throw "Destino incorreto." }
# Validate each exact release asset and compute full ISO hash without joining on disk.
$combined = [Security.Cryptography.SHA256]::Create()
$buffer = New-Object byte[] (4MB)
try {
    foreach ($part in $parts) {
        $path = Join-Path $dir $part.Name
        if ((Get-Item -LiteralPath $path).Length -ne $part.Size) { throw "Tamanho divergente: $path" }
        if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $part.Hash) { throw "Hash divergente: $path" }
        $stream = [IO.File]::OpenRead($path)
        try {
            while (($n = $stream.Read($buffer,0,$buffer.Length)) -gt 0) {
                [void]$combined.TransformBlock($buffer,0,$n,$buffer,0)
            }
        } finally { $stream.Dispose() }
        Write-Host "OK: $($part.Name)"
    }
    [void]$combined.TransformFinalBlock([byte[]]@(),0,0)
    $hash = [BitConverter]::ToString($combined.Hash).Replace("-","").ToLowerInvariant()
} finally { $combined.Dispose() }
$stage = Join-Path ([IO.Path]::GetTempPath()) ("annios-release-" + [guid]::NewGuid().ToString("N"))
[void](New-Item -ItemType Directory -Path $stage)
try {
    $encoding = New-Object System.Text.UTF8Encoding($false)
    $checks = Join-Path $stage "SHA256SUMS"
    $partChecks = Join-Path $stage "PARTS-SHA256SUMS"
    [IO.File]::WriteAllText($checks,("$hash  $nome"+[char]10),$encoding)
    [IO.File]::WriteAllText($partChecks, (($parts | ForEach-Object { "$($_.Hash)  $($_.Name)" }) -join [char]10)+[char]10,$encoding)
    # Verify checksum files against the exact private QA release asset digests.
    if ((Get-FileHash -LiteralPath $checks -Algorithm SHA256).Hash.ToLowerInvariant() -ne "41119230846869c0dd4c9680a441594246d88db7fef37ec88fb7f22df5ad0880") { throw "Checksum integral nao coincide com a release homologada." }
    if ((Get-FileHash -LiteralPath $partChecks -Algorithm SHA256).Hash.ToLowerInvariant() -ne "531f0138c94a01a1623922a67bd18433116cabb0a83d911e6421ad4eb78fcbcc") { throw "Manifesto das partes divergente." }
    $notes = Join-Path $stage "notes.md"
    [IO.File]::WriteAllText($notes,@"
ANNiOS Lite 0.1 Alpha 11 - versao experimental AMD64.

Instalacao GTK e boot do disco instalado aprovados em VM BIOS; HDA e AC97 virtuais aprovados.
Audio fisico, instalacao UEFI e auditoria visual integral permanecem pendentes.
Baixe ambas as partes, confira os checksums e reuna a ISO.
Leia os guias de instalacao e integridade no README.
Antes de publicar este rascunho, revise e disponibilize as fontes correspondentes e avisos de licenca exigidos.
"@,$encoding)
    # No --clobber and no automatic publication. Existing tags/releases cause failure.
    $existing = gh release list --repo $repo --limit 100 --json tagName
    if ($LASTEXITCODE -ne 0) { throw "Nao foi possivel consultar releases." }
    if (($existing | ConvertFrom-Json | Where-Object { $_.tagName -eq $tag })) { throw "Release existente; nao sera sobrescrita." }
    $assets = @($parts | ForEach-Object { Join-Path $dir $_.Name }) + @($checks,$partChecks)
    gh release create $tag --repo $repo --target main --draft --prerelease --title "ANNiOS Lite 0.1 Alpha 11" --notes-file $notes @assets
    if ($LASTEXITCODE -ne 0) { throw "Falha no upload. Inspecione o rascunho existente antes de tentar novamente." }
    gh release view $tag --repo $repo --json url,isDraft,assets
    if ($LASTEXITCODE -ne 0) { throw "Nao foi possivel confirmar o rascunho." }
    Write-Host "Rascunho enviado. Revise licencas/fontes e arquivos antes de publicar."
} finally { Remove-Item -LiteralPath $stage -Recurse -Force }
