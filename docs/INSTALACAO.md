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

## Critérios obrigatórios para a próxima revisão (Alpha 12)

- Instalador gráfico inicia em português brasileiro, com teclado brasileiro, tanto em BIOS quanto em UEFI; idioma e teclado continuam alteráveis.
- O usuário escolhe o disco e confirma explicitamente qualquer operação destrutiva. Nenhum particionamento automático sem consentimento. A criação da conta ocorre somente no primeiro boot, conforme o fluxo abaixo.
- Sistema instalado mantém pt_BR.UTF-8, teclado correto e interface XFCE em português após reiniciar, inclusive sem internet.
- Testar som real em alto-falante e fone, entrada de microfone, HDMI e USB em equipamentos físicos. HDA/AC97 em VM não substituem esses testes.
- Validar fluxo de instalação e primeiro uso com usuários iniciantes, incluindo tela de boas-vindas, volume, Wi-Fi, aplicativos e atualização, sem exigir terminal.
- Preservar identidade original do ANNiOS, baixo consumo e opção de firmware livre; documentar separadamente componentes proprietários e condições de redistribuição.

**Estado:** critérios de aceite, não resultados de homologação.

## Alpha 12 — instalação expressa e primeiro acesso (requisito de produto)

**Decisão:** separar a instalação do sistema da personalização. Avaliar Calamares em modo OEM de duas fases, preservando o instalador Alpha 11 como contingência de desenvolvimento até homologar o novo fluxo. Referência: https://github.com/calamares/calamares/wiki/Deploy-OEM . Não ativar a nova opção de boot antes de o assistente de primeiro acesso estar integrado e testado.

### Fase 1 — instalação

- Tela inicial em pt-BR: Instalar ANNiOS / Experimentar sem instalar.
- Pré-configurar pt_BR.UTF-8, teclado brasileiro, fuso America/Sao_Paulo e hostname local gerado sem conflito; permitir ajuste posterior.
- O único passo obrigatório de decisão antes da cópia é selecionar e confirmar o disco/modo de instalação. Mostrar modelo, capacidade, sistemas detectados e consequências; nunca apagar disco sem consentimento explícito. Preservação/dual boot somente quando suportado e validado.
- Não coletar nome, login, senha, domínio, espelho, seleção de pacotes ou parâmetros Linux. Instalar offline e exibir progresso e mensagem de reinicialização. Opções avançadas ficam separadas.

### Fase 2 — primeiro boot no disco instalado

- Abrir automaticamente o assistente ANNiOS em português, independente de internet e sem exigir terminal. Criar nome/login e senha pessoal nesta fase; permitir corrigir teclado antes da senha. Wi-Fi, teste de som, acessibilidade, aparência e atualizações podem ser adiados.
- Usar sessão temporária restrita de provisionamento, sem senha compartilhada, root bloqueado, sem sudo irrestrito, sem serviços remotos e sem acesso ao desktop normal antes da criação da conta. Operações privilegiadas somente por mecanismo restrito, autenticado/autorizado conforme o estado de provisionamento e validado.
- Não registrar senhas nem gravá-las em argumentos, arquivos de configuração ou logs. Confirmar criação e possibilidade de login da conta final antes de desativar autologin e remover a conta temporária; não apagar dados pessoais. Concluir de forma idempotente, retomando após interrupção, sem deixar sessão privilegiada aberta.

### Critérios de aceitação bloqueantes

- Instalação BIOS e UEFI sem qualquer tela de conta/senha; confirmar disco em todos os caminhos destrutivos; não depender de rede.
- Primeiro boot sem a ISO abre o guia em pt-BR; reinício durante o guia permite retomada; falha na criação da conta não bloqueia acesso ao guia.
- Conta pessoal criada com credenciais próprias, login funcional e privilégios administrativos somente conforme a política. Nenhuma credencial padrão, conta temporária ou regra de autologin persistente após finalizar.
- Testar áudio físico e periféricos, locale persistente, teclado ABNT e consumo de memória em hardware de baixo desempenho.
- Atualizar testes automatizados de instalação para o fluxo em duas fases e validar com usuários iniciantes. A mudança é especificação, não evidência de implementação ou homologação.

## Alpha 12 — repositórios APT e atualizações

O build passa a declarar explicitamente os espelhos upstream da versão trixie, atualizações, segurança, validação de assinaturas e índices APT, com apt, ca-certificates e debian-archive-keyring na lista de pacotes. Isso não comprova que as fontes sobrevivam ao instalador: é necessário verificar após boot pelo disco instalado, sem a ISO.

Critérios bloqueantes com rede disponível: `command -v apt`, `command -v sudo`, `sudo apt-get update -o APT::Update::Error-Mode=any`, `apt-cache policy` e instalação real de um pacote de teste não pré-instalado; repetir após instalação offline e conexão posterior, BIOS e UEFI. Verificar fontes trixie, trixie-updates e trixie-security, sem entradas cdrom ativas exigindo a ISO e sem erros de assinatura. Distinguir falhas de DNS, rede, permissões, PATH e pacotes ausentes. Não desabilitar autenticação APT.

Canal próprio ANNiOS: publicar pacotes .deb versionados (interface, configuração inicial, ferramentas, correções) e seus fontes/licenças, metadados Packages e Release/InRelease assinados por chave dedicada, HTTPS, distribuição de chave pública com Signed-By, canais experimental e estável separados. Não adicionar URL ainda não publicada às fontes do cliente. A chave privada nunca fica no GitHub público. Exigir instalação, atualização, rejeição de assinatura inválida e teste de regressão antes de ativar o canal. Synaptic permanece disponível enquanto a central gráfica própria não estiver pronta.

Estado: alterações de build propostas; servidor APT próprio, assinatura, publicação, integração no cliente e teste real ainda pendentes.

## Alpha 12 — data e hora

Incluir tzdata e systemd-timesyncd, configurar America/Sao_Paulo na instalação e disponibilizar Data e hora no menu, com ajuste de fuso, NTP e data/hora manual via timedatectl e autorização PolicyKit. Não liberar privilégios administrativos sem autenticação. A integração ao relógio do painel e ao assistente de primeiro boot permanece pendente.

Teste após instalação: verificar `timedatectl status`, fuso persistente após reinício, serviço NTP ativo e sincronização real quando a rede estiver disponível; testar alteração manual offline, reativação do NTP e autorização administrativa na interface. Verificar RTC e coexistência com Windows, sem alterar automaticamente a política de RTC. Validar data correta antes de testar HTTPS e APT. Não declarar a função homologada antes de testar no disco instalado.

## Alpha 12 — documentos PDF

Definir Atril como leitor padrão de PDF no XFCE, incluir banco MIME e utilitários Poppler. Testar `xdg-mime query default application/pdf` em uma sessão gráfica de usuário novo e abrir PDF real com duplo clique no Thunar, inclusive offline, com espaços e acentos no nome. Validar renderização de documentos com múltiplas páginas, fontes incorporadas, busca, zoom, impressão, exportação via LibreOffice e formulários AcroForm compatíveis. Testar miniaturas, acessibilidade e associação após reinicialização. Edição via LibreOffice Draw tem limitações de fidelidade; não equivale a editor completo. Impressão em impressoras físicas depende de configuração e testes de CUPS/drivers. Não considerar homologado apenas por presença do executável.

## Alpha 12 — consistência visual e identidade

Usar os mesmos arquivos de painel XFCE e Whisker como padrão global e em /etc/skel, sem regravar preferências do usuário a cada login. O instalador Live recebe entrada de menu própria via precedência XDG; verificar a resolução da entrada e ocultá-la no sistema instalado quando a instalação não for aplicável. Não alterar nomes técnicos de pacotes, caminhos, repositórios, licenças ou atribuições legais upstream.

Critérios bloqueantes: capturar telas em Live, primeiro boot instalado e três reinicializações; criar uma conta adicional e comparar painel inferior, menu Iniciar, ícones, favoritos e relógio. Alterar uma preferência voluntariamente e confirmar persistência. Validar múltiplas resoluções, diferentes monitores e ausência de painel duplicado. Inspecionar menu de aplicativos em pt-BR, categorias, busca, atalhos, menus de contexto, login, desligamento, papel de parede e tela Sobre; eliminar marca residual de distribuição onde representa a identidade do ANNiOS, mantendo atribuições técnicas e legais. Verificar que aplicativos e atualizações permanecem operacionais. Não considerar corrigido até teste gráfico real.

## Alpha 12 — ferramentas gráficas e manutenção

A central de controle ANNiOS é uma camada gráfica leve em português sobre as ferramentas do sistema. Inclui rede, data/hora, som, energia, tela, teclado, aparência, aplicativos/atualizações (Synaptic, com autenticação administrativa), ajuda offline e cópia de arquivos para uma nova pasta. O guia de primeiros passos é lançado automaticamente após o primeiro login em uma conta pessoal no sistema instalado; não aparece em Live nem é executado como root, e registra conclusão por usuário somente ao selecionar Concluir. Não cria contas: o fluxo OEM sem perguntas de conta durante instalação ainda não foi implementado. Backup não é imagem de sistema e não oferece restauração automática; falhas de cópia preservam o resultado parcial sem substituir cópias anteriores.

Validar em sessão XFCE real: cada ação da central, autorização administrativa, abertura de Synaptic e instalação/atualização com fontes assinadas, funcionamento offline do guia, retomada ao cancelar, cópia com arquivos de nomes acentuados, destino dentro da origem rejeitado, falha por falta de espaço, teste sonoro audível e diagnóstico salvo. Testar Bluetooth, impressão e digitalização em dispositivos físicos; presença de pacotes não certifica suporte de hardware. Registrar bateria, idioma, identidade visual, persistência do painel, login gráfico, UEFI e áudio físico.

O script scripts/build-packages.sh produz um .deb experimental annios-desktop-tools e pode preparar índices APT assinados somente com uma chave privada autorizada já disponível no ambiente do mantenedor. Não há servidor publicado nem chave distribuída nesta etapa. O pacote usa /usr/bin conforme a política Debian; a transição dos arquivos antigos em /usr/local/bin precisa ser testada antes de oferecer a atualização a instalações existentes. Não instalar o pacote experimental em produção. Exigir teste de atualização/migração, assinatura e rejeição de metadados adulterados, HTTPS, Signed-By, política de rotação/expiração e revisão das licenças antes de ativar o repositório. Não inserir chaves privadas no código ou logs.
