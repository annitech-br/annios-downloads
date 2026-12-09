<div align="center">

<img src="assets/logo.png" alt="ANNiOS" width="440">

**Tecnologia livre. Autonomia digital. Engenharia brasileira.**

Distribuição GNU/Linux de software livre e código aberto desenvolvida pela AnnITech.

Desenvolvido por Juan Pablo {O'P4nd4}.

[![Código próprio: MIT](https://img.shields.io/badge/c%C3%B3digo_pr%C3%B3prio-MIT-102A43)](source/lite-alpha11/LICENSE)

![Canal](https://img.shields.io/badge/canal-experimental-F96C28)
![Arquitetura](https://img.shields.io/badge/arquitetura-amd64-102A43)
![Desktop](https://img.shields.io/badge/desktop-XFCE-102A43)
![Idioma](https://img.shields.io/badge/idioma-pt--BR-102A43)

[**Código-fonte**](source/README.md) · [**Downloads oficiais — SourceForge**](https://sourceforge.net/projects/annios/files/Lite/0.1-alpha11/) · [Site oficial](https://annitech-br.github.io/annios/) · [Instalação](docs/INSTALACAO.md) · [Verificar integridade](docs/INTEGRIDADE.md) · [Suporte](https://github.com/annitech-br/annios-downloads/issues)

</div>

## Conheça o ANNiOS Lite

<table><tr><td width="170"><img src="assets/panda.jpg" alt="Mascote original ANNiOS" width="160"></td><td>O ANNiOS Lite é uma distribuição brasileira baseada em Debian 13, com XFCE e foco no reaproveitamento de computadores, autonomia digital e inclusão. A identidade original da AnnITech acompanha o ambiente de trabalho.</td></tr></table>

## Propósito socioambiental — ANNiOS Lite

Esta edição foi concebida especialmente para contribuir com o reaproveitamento responsável de computadores, inclusive equipamentos doados, e a ampliação da infraestrutura tecnológica de organizações da sociedade civil, ONGs e iniciativas comunitárias, sociais, culturais e educacionais.

**Menos descarte. Mais acesso. Tecnologia livre.**

A proposta articula software livre, eficiência computacional, economia circular, inclusão digital e responsabilidade socioambiental, em colaboração com o ecossistema GNU/Linux. Não pressupõe superioridade técnica nem impactos ambientais ou sociais já comprovados.

- [Manifesto ANNiOS Lite](MANIFESTO.md) — fundamentos e compromissos institucionais.
- [White paper técnico-científico](docs/WHITE-PAPER.md) — referências, limites das evidências, hipóteses e protocolo de avaliação reproduzível.

Desenvolvido por Juan Pablo {O'P4nd4}.

## Software livre e código aberto

O código próprio do ANNiOS, incluindo scripts de compilação, configuração do sistema, instalador e testes, está disponível publicamente sob a licença MIT original. Consulte a [revisão Alpha 11](source/lite-alpha11), as [instruções de compilação](source/README.md) e as [diretrizes de contribuição](CONTRIBUTING.md).

A imagem Alpha 11 inclui componentes de firmware não livre da seção `non-free-firmware` do Debian para compatibilidade de hardware. Portanto, não é uma distribuição integralmente livre de componentes proprietários. O código-fonte correspondente dos pacotes de terceiros e a revisão das condições de redistribuição ainda são requisitos para publicar a ISO.

## Downloads

| Edição | Versão | Arquitetura | Tamanho | Disponibilidade |
| --- | --- | --- | --- | --- |
| Lite | 0.1 Alpha 11 | amd64 (x86-64) | 2,265 GB | Enviado ao SourceForge; espelhos pendentes de verificação |

A Alpha 11 passou por instalação gráfica automatizada e reinicialização pelo disco instalado em máquina virtual, além de testes Live e áudio virtual HDA/AC97. Ainda não é uma versão estável: áudio físico, instalação UEFI e revisão visual integral estão pendentes.

A ISO completa, o arquivo SHA256SUMS e o inventário packages.tsv foram enviados ao [SourceForge](https://sourceforge.net/projects/annios/files/Lite/0.1-alpha11/) em 8 de dezembro de 2026. A disponibilidade pública nos espelhos e a revisão de redistribuição permanecem pendentes de confirmação. Não é necessário reunir partes para a ISO completa. Os arquivos automáticos “Source code” do GitHub não são imagens instaláveis.

## Antes de instalar

| Item | Referência |
| --- | --- |
| Processador | 64 bits, x86-64 |
| Memória | 2 GB (meta); 4 GB recomendados para avaliação |
| Disco | 16 GB (meta); 20 GiB usados no teste de instalação virtual |
| Mídia | Pendrive de 8 GB ou máquina virtual |
| Sistema | Interface XFCE em português brasileiro |

Os requisitos mínimos são metas de engenharia, não resultados de certificação em todos os equipamentos. Faça backup e teste o ambiente Live antes de alterar discos físicos.

## Comece por aqui

1. Consulte o [SourceForge](https://sourceforge.net/projects/annios/files/Lite/0.1-alpha11/).
2. Após a confirmação de publicação e redistribuição, obtenha a ISO completa e SHA256SUMS.
3. [Verifique a integridade da ISO](docs/INTEGRIDADE.md).
4. [Siga o guia de instalação](docs/INSTALACAO.md).

## Documentação e comunidade

- [Histórico de versões](CHANGELOG.md)
- [Relatar um problema](https://github.com/annitech-br/annios-downloads/issues/new/choose)
- [Política de segurança](SECURITY.md)
- [Licenças e código-fonte correspondente](docs/LICENCIAMENTO.md)
- [Publicação de releases (mantenedores)](docs/PUBLICACAO.md)
- [Manifesto técnico Alpha 11](releases/lite-alpha11.json)

Este repositório público reúne o código-fonte da distribuição e seu canal oficial de downloads. O histórico interno de desenvolvimento e os registros privados de homologação permanecem separados. Não distribuímos imagens não verificadas como versões estáveis.

---

<div align="center"><strong>AnnITech · Brasil · Pesquisa, desenvolvimento e inovação</strong></div>
