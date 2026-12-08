# Código-fonte aberto do ANNiOS Lite

## Alpha 11

Snapshot público da revisão homologada `23026e6b245d3ea963d927b40089ab4fc0d364c6`. A licença MIT original do código próprio está em [LICENSE](lite-alpha11/LICENSE). Foram conferidos 87 arquivos da base, incluindo scripts, overlay, perfis, manifestos e arquivos compactados de identidade. Também estão disponíveis o workflow segmentado utilizado na homologação e dois guias técnicos. Os arquivos de CI internos e o histórico privado não são necessários para construir o sistema.

## Compilar em uma VM Debian 13 amd64

```bash
git clone https://github.com/annitech-br/annios-downloads.git
cd annios-downloads/source/lite-alpha11
bash scripts/validate.sh
sudo bash scripts/install-build-deps.sh
sudo bash scripts/build.sh
cd dist && sha256sum -c SHA256SUMS
```

O [workflow segmentado de referência](lite-alpha11/.github/workflows/build-staged.yml) registra a sequência efetivamente homologada. Ele está em uma subpasta e não é executado automaticamente neste repositório. A compilação pública não foi executada neste snapshot; os repositórios Debian são mutáveis, portanto o resultado pode diferir da ISO homologada. Para reproduzir exatamente a seleção de pacotes, ainda é preciso disponibilizar as versões e fontes upstream correspondentes.

A licença de cada componente de terceiros é preservada; a ISO inclui firmware não livre. O snapshot não substitui o fornecimento das fontes correspondentes de todos os pacotes sujeitos a essa obrigação. Consulte [Licenciamento](../docs/LICENCIAMENTO.md).
