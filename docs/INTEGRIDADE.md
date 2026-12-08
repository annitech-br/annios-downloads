# Integridade da ISO

## ISO completa — SourceForge

A ISO Alpha 11 foi enviada em arquivo único, com 2.264.924.160 bytes, ao [SourceForge](https://sourceforge.net/projects/annios/files/Lite/0.1-alpha11/). Obtenha o arquivo `annios-lite-0.1-alpha11-amd64.iso` e o `SHA256SUMS` da mesma pasta quando a publicação for confirmada. Não é necessário juntar partes.

No Windows, na pasta dos downloads, execute:

```powershell
Get-FileHash -Algorithm SHA256 .\annios-lite-0.1-alpha11-amd64.iso
Get-Content .\SHA256SUMS
```

Compare os 64 caracteres hexadecimais do SHA-256. No Linux:

```bash
sha256sum -c SHA256SUMS
```

Se o hash não corresponder, não use a ISO. O checksum verifica integridade em relação ao manifesto, não substitui assinatura digital. A integridade da cópia remota ainda requer confirmação.

## Alternativa: reconstrução de partes

As instruções seguintes aplicam-se apenas quando a distribuição em partes estiver disponível.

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
