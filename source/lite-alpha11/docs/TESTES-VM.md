# Homologação manual em QEMU

O teste automatizado do pipeline inicializa o kernel/initrd diretamente. Este procedimento adicional testa a cadeia real de boot pela mídia, o ambiente gráfico e a instalação. Nenhum resultado é declarado antecipadamente.

## Preparação (Debian 13 amd64)

```bash
sudo apt-get install qemu-system-x86 qemu-system-gui qemu-utils ovmf
```

Baixe o artefato experimental do GitHub Actions, extraia a ISO e o arquivo SHA256SUMS no mesmo diretório. Execute em um desktop Linux com interface gráfica. O script valida a integridade da imagem e utiliza KVM quando disponível, ou TCG caso contrário. A rede fica desabilitada. O modo UEFI não verifica Secure Boot.

## Matriz mínima

```bash
ISO=dist/annios-lite-0.1-alpha2-amd64.iso
bash scripts/test-vm.sh "$ISO" bios 4096 live
bash scripts/test-vm.sh "$ISO" uefi 4096 live
bash scripts/test-vm.sh "$ISO" bios 2048 live
bash scripts/test-vm.sh "$ISO" uefi 2048 live
bash scripts/test-vm.sh "$ISO" uefi 4096 install
bash scripts/test-vm.sh "$ISO" bios 4096 install
```

No modo install, o script cria um disco virtual descartável de 20 GiB. Desligue a VM depois de concluir a instalação; o script executará um segundo boot sem a ISO, mantendo o mesmo disco e estado UEFI. Ao fechar a segunda sessão, os arquivos temporários são removidos. Esse procedimento não valida o requisito de armazenamento mínimo de 16 GB, que exige teste separado.

## Evidências

Para cada caso, registrar hash da ISO, firmware, RAM, aceleração, duração do boot, tela de menu, desktop, idioma, resolução, logotipo, papel de parede, menu de aplicativos e central de boas-vindas. Confirmar que a segunda sessão instalada inicia sem ISO. Guardar capturas sem dados pessoais e registrar erros.

| Caso | Estado inicial |
| --- | --- |
| BIOS live 4 GiB | Pendente |
| UEFI live 4 GiB | Pendente |
| BIOS live 2 GiB | Pendente |
| UEFI live 2 GiB | Pendente |
| UEFI instalação 4 GiB | Pendente |
| BIOS instalação 4 GiB | Pendente |

Somente marcar aprovado mediante execução e evidência. Testes de Wi-Fi, áudio real, suspensão, Secure Boot e desempenho permanecem separados.
