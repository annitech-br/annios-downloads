# Integridade e reconstrução da ISO

A Alpha 11 possui duas partes: `annios-lite-0.1-alpha11-amd64.iso.part-000` (1.800.000.000 bytes) e `annios-lite-0.1-alpha11-amd64.iso.part-001` (464.924.160 bytes). A ISO reunida tem 2.264.924.160 bytes. Baixe também SHA256SUMS e PARTS-SHA256SUMS da mesma release. Os hashes conferem integridade em relação ao manifesto oficial, não substituem uma assinatura digital.

## Windows

Na pasta dos downloads, abra PowerShell. Use o [script de verificação](../scripts/reunir-alpha11.ps1) com as duas partes na mesma pasta:

```powershell
.\reunir-alpha11.ps1 -Pasta .
```

Ou use CMD para reunir os arquivos **após conferir as partes**:

```cmd
copy /b annios-lite-0.1-alpha11-amd64.iso.part-000+annios-lite-0.1-alpha11-amd64.iso.part-001 annios-lite-0.1-alpha11-amd64.iso
certutil -hashfile annios-lite-0.1-alpha11-amd64.iso SHA256
```

Compare o resultado com SHA256SUMS. Caso não corresponda, não use a ISO.

## Linux

```bash
sha256sum -c PARTS-SHA256SUMS
cat annios-lite-0.1-alpha11-amd64.iso.part-000 annios-lite-0.1-alpha11-amd64.iso.part-001 > annios-lite-0.1-alpha11-amd64.iso
sha256sum -c SHA256SUMS
```

Não continue se qualquer verificação falhar. Preserve os arquivos originais até validar a ISO. Reserve aproximadamente 2,3 GB adicionais para a montagem.
