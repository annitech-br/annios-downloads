# Publicar uma versão (mantenedores)

A distribuição utiliza Releases, não commits de imagens ISO. Não copie logs internos, credenciais, nem o repositório privado inteiro.

## Alpha 11

No Windows, com GitHub CLI instalado, faça login na conta com permissão de escrita em annitech-br/annios-downloads. Baixe [publicar-alpha11.ps1](../scripts/publicar-alpha11.ps1). Abra PowerShell na pasta do script e execute:

```powershell
gh auth login
.\publicar-alpha11.ps1 -Pasta "D:\AnniOS"
```

O script confere tamanhos e SHA-256 das duas partes, calcula o SHA-256 combinado sem gravar outra ISO, confere os manifestos contra os hashes da release homologada e envia uma pré-release **em rascunho**. Não sobrescreve releases anteriores e não publica automaticamente.

## Antes de publicar

- [ ] Conferir a presença e integridade de todos os assets.
- [ ] Revisar o inventário de pacotes, avisos e disponibilizar as fontes correspondentes conforme [licenças](LICENCIAMENTO.md).
- [ ] Conferir que não há dados pessoais, credenciais ou artefatos internos na distribuição.
- [ ] Manter a indicação de versão experimental e descrever limitações.
- [ ] Publicar o rascunho no GitHub Releases e testar os downloads sem autenticação.
- [ ] Atualizar a disponibilidade do README e o manifesto da versão.

Para versões futuras, atualizar os manifestos com os hashes da compilação aprovada. Não reutilizar hashes da Alpha 11.
