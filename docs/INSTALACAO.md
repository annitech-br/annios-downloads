# Instalação do ANNiOS Lite

> A Alpha 11 é experimental. O teste automatizado confirmou instalação gráfica e boot do sistema instalado em VM BIOS. Instalação UEFI, áudio físico e todas as telas ainda exigem homologação.

## Antes de começar

Faça backup dos seus arquivos e tenha uma mídia de recuperação do sistema atual. Use somente os arquivos da release oficial. Confira os [checksums](INTEGRIDADE.md) antes de iniciar. Não use o computador principal para o primeiro teste.

## VirtualBox

1. Crie uma VM Linux, Debian 64 bits, com 4 GB de RAM (se o host comportar), 2 CPUs e disco virtual dinamicamente alocado de 20 GiB. Deixe espaço suficiente no host.
2. Selecione a ISO reunida como mídia óptica. Inicialize primeiro no modo Live para conferir interface, teclado e rede.
3. Reinicie e escolha a opção de instalação gráfica do menu. Escolha o idioma, o teclado, o usuário e o disco virtual.
4. Confira cuidadosamente o disco selecionado antes de confirmar o particionamento. Após instalar, remova a ISO e reinicie pelo disco virtual.
5. Teste login, som, rede e desligamento.

## Pendrive

Use um pendrive de pelo menos 8 GB. Em Rufus ou ferramenta equivalente, escolha a ISO completa e confira o dispositivo de destino. **O conteúdo do pendrive poderá ser apagado.** Inicialize pelo menu de boot do computador. Teste o Live antes de instalar. Não altere Secure Boot ou partições sem entender o impacto. A instalação definitiva em hardware ainda não está certificada.

## Problemas

Reporte a versão, equipamento, RAM, modo BIOS/UEFI, etapa e mensagem de erro em [Issues](https://github.com/annitech-br/annios-downloads/issues). Para áudio, execute `annios-audio-info` no Live. Revise os logs para remover dados pessoais e credenciais antes de compartilhá-los.
