# ANNiOS Lite — Fundamentação técnico-científica

**White paper técnico | v1.0 | 8 de dezembro de 2026**

AnnITech · Desenvolvido por Juan Pablo {O'P4nd4}

**Natureza:** documento institucional de fundamentação e protocolo de avaliação proposto. Não constitui artigo revisado por pares, certificação, avaliação de ciclo de vida concluída ou relatório de impacto comprovado.

## Resumo

O ANNiOS Lite é uma distribuição GNU/Linux brasileira cuja proposta de engenharia considera computadores de gerações anteriores e contextos de restrição de recursos computacionais e conectividade. Seu público prioritário são organizações da sociedade civil (OSCs), ONGs, associações comunitárias e iniciativas sociais, educacionais e culturais. O objetivo é contribuir para o aproveitamento responsável de equipamentos, inclusive doados, articulando software livre, economia circular e autonomia digital. Este documento estabelece a fundamentação, delimita hipóteses, explicita limitações e apresenta um protocolo para futuras avaliações reproduzíveis.

**Palavras-chave:** GNU/Linux; software livre; economia circular; inclusão digital; recondicionamento; sociedade civil; avaliação de ciclo de vida; eficiência computacional.

## 1. Problema e escopo

O acesso significativo às tecnologias depende de dispositivos adequados, qualidade e disponibilidade de conexão, capacidade econômica, competências e segurança [1]. No Brasil, a pesquisa TIC Organizações Sem Fins Lucrativos fornece uma base empírica para compreender a apropriação das TIC por essas instituições [2]. A disponibilidade de um computador ou de um sistema operacional, isoladamente, não comprova inclusão digital.

Doações de equipamentos podem ampliar a infraestrutura das OSCs quando associadas a diagnóstico técnico, recondicionamento, formação, suporte e destinação ambientalmente adequada. O ANNiOS Lite pretende atuar na camada de software desse processo, sem alegar operar um programa de doações ou substituir políticas públicas.

A proposta não reivindica pioneirismo ou exclusividade. Integra um ecossistema de distribuições e comunidades GNU/Linux com objetivos convergentes.

## 2. Fundamentação ambiental

O Global E-waste Monitor 2024 documenta o problema mundial dos resíduos eletrônicos [3]. Estudos de avaliação de ciclo de vida (ACV) sobre reutilização comercial de notebooks oferecem evidências contextuais de benefícios potenciais do reaproveitamento [4]. Não é válido extrapolar automaticamente os resultados desses estudos para todos os computadores ou atribuí-los ao ANNiOS.

A idade do equipamento não basta para determinar a melhor alternativa ambiental. A decisão deve considerar a expectativa de serviço adicional, a energia em uso, a intensidade de carbono da eletricidade, a fabricação de substitutos, reparos, transporte e destinação final.

### 2.1. Protocolo ambiental proposto

Adotar a estrutura de ACV das ISO 14040 e 14044 [5,6], sem declarar conformidade ou certificação antes de avaliação apropriada.

- Unidade funcional inicial: um posto de trabalho funcional durante um ano, para uma carga de trabalho e nível de serviço explicitamente definidos.
- Cenários: manter/recondicionar equipamento existente; substituí-lo por equipamento novo equivalente; quando pertinente, reutilizar outra máquina.
- Limites: fabricação, peças de reposição, transporte, eletricidade em uso, manutenção e fim de vida. Declarar regras de alocação de impactos e horizonte temporal.
- Inventário: potência medida na tomada, horas de uso, origem e ano dos fatores de emissão, massa dos equipamentos, reparos e destinação.
- Indicadores: kWh por posto-ano, kg CO2e por unidade funcional, massa destinada à reutilização e à destinação adequada, meses adicionais de serviço.
- Análise de sensibilidade: intensidade de carbono, duração do serviço, taxa de substituição de compras, consumo de energia e probabilidade de falha.
- Contabilizar equipamentos efetivamente reutilizados; não equiparar automaticamente massa reaproveitada a resíduos evitados nem atribuir créditos ambientais em duplicidade.
- Publicar pressupostos, incertezas, fontes dos fatores e limitações. Não publicar estimativas de carbono evitado como resultados observados.

O benefício ambiental líquido é hipótese a investigar, não uma propriedade inerente ao sistema operacional.

## 3. Software livre e licenciamento

A filosofia do software livre fundamenta-se nas liberdades de executar, estudar, modificar e redistribuir programas [7]. O código próprio do ANNiOS encontra-se publicado sob licença MIT. A imagem Alpha 11, segundo o README e a documentação de licenciamento do projeto, inclui firmware não livre para ampliar a compatibilidade de hardware. Portanto, não deve ser descrita como integralmente livre de componentes proprietários ou como certificada pela Free Software Foundation.

A origem dos componentes, seus avisos legais, direitos de redistribuição e disponibilização de código-fonte correspondente, quando exigida, devem permanecer documentados. A marca institucional não substitui a atribuição técnica e jurídica de terceiros.

Referências do projeto: [licenciamento](LICENCIAMENTO.md), [código-fonte](../source/README.md), [README](../README.md).

## 4. Estado documentado da engenharia

A referência consultada é a Alpha 11, conforme o README do repositório em 08/12/2026. Arquitetura amd64, ambiente XFCE e interface em português brasileiro. As metas de engenharia são 2 GB de RAM e 16 GB de armazenamento; não são requisitos mínimos certificados. O README informa 4 GB recomendados para avaliação e 20 GiB utilizados no teste virtual de instalação.

O repositório relata testes Live, instalação gráfica automatizada, reinicialização pelo disco instalado em máquina virtual e áudio virtual HDA/AC97. Áudio físico, instalação UEFI e revisão visual integral permanecem pendentes. A ISO não estava publicada no canal oficial na data de referência. Os arquivos automáticos de código-fonte não são ISOs instaláveis.

Esses registros são evidências internas documentadas, não verificação independente. Não autorizam alegações de compatibilidade universal, desempenho superior ou segurança absoluta. A edição amd64 não contempla automaticamente equipamentos com processadores exclusivamente de 32 bits.

## 5. Questões de pesquisa e hipóteses

| ID | Questão | Hipótese a testar | Evidência necessária |
| --- | --- | --- | --- |
| H1 | Eficiência computacional | O sistema pode executar tarefas institucionais em máquinas de recursos limitados com desempenho adequado | Benchmarks em hardware físico e tarefas reais |
| H2 | Conectividade | Tarefas locais e aplicações adequadas podem preservar parte da operação sob rede degradada | Testes com perfis de rede controlados |
| H3 | Ambiente | A extensão da vida útil pode reduzir impactos em determinados cenários | ACV comparativa e análise de sensibilidade |
| H4 | Economia | O reaproveitamento pode reduzir custos totais em contextos específicos | TCO comparativo, incluindo suporte e energia |
| H5 | Inclusão | A solução, associada a equipamentos adequados, suporte e formação, pode melhorar capacidade operacional | Estudo piloto com OSCs, avaliação antes e depois |

Hipóteses poderão ser rejeitadas. Resultados negativos e falhas devem ser registrados, sem seleção apenas dos resultados favoráveis.

## 6. Protocolo de avaliação técnica reproduzível

### 6.1. Desenho experimental

- Selecionar equipamentos físicos amd64 de diferentes gerações, com configurações de 2, 4 e 8 GB de RAM quando disponíveis; registrar CPU, GPU, disco, firmware, periféricos, idade e estado de conservação.
- Comparar com pelo menos uma distribuição leve GNU/Linux e a configuração anterior do equipamento, quando funcional e pertinente.
- Utilizar versões identificadas por hash, configurações equivalentes, mesmos aplicativos e arquivos de teste. Documentar diferenças inevitáveis de configuração e não desativar mecanismos de segurança apenas para melhorar desempenho.
- Realizar pelo menos cinco repetições das tarefas temporizadas por configuração; alternar a ordem, distinguir inicialização fria e quente, controlar atualizações em segundo plano e registrar condições ambientais.
- Definir critérios de aceitação antes dos ensaios com base nas necessidades reais das OSCs; divulgar falhas, medianas, dispersão e tamanho amostral. Não generalizar a amostra a todo o parque de computadores.
- Registrar scripts, versões das ferramentas, dados brutos anonimizados, logs e instruções de reprodução em diretório próprio.

### 6.2. Métricas

| Indicador | Unidade | Método proposto |
| --- | --- | --- |
| RAM em repouso | MiB | MemAvailable e uso de swap após estabilização |
| CPU em repouso e tarefa | % e CPU-s | Amostragem temporal com carga padronizada |
| Inicialização | s | Medição até ambiente de trabalho utilizável |
| Armazenamento | GiB | Espaço utilizado após instalação e atualização |
| Tarefas de escritório | s; sucesso/falha | Abrir, editar, salvar e exportar documento padronizado |
| Navegação | s; sucesso/falha | Fluxos web definidos, com condições de rede registradas |
| Energia | Wh/tarefa | Medidor externo na tomada, incluindo periféricos conforme escopo |
| Rede | MiB; RTT; perda | Captura de contadores e emulação controlada |
| Compatibilidade | n/N | Matriz por hardware: vídeo, áudio, Wi-Fi, USB, UEFI |
| Estabilidade | falhas/hora; reinícios | Sessões prolongadas com tarefas equivalentes |
| Acessibilidade | conclusão de tarefas; barreiras | Testes com tecnologias assistivas e usuários participantes |

### 6.3. Rede e autonomia operacional

Em laboratório isolado, emular condições com largura de banda simétrica de 1, 5 e 20 Mbit/s, RTT-alvo de 30, 150 e 300 ms, perda de pacotes de 0%, 1% e 3%, além de um cenário offline. Esses níveis são exemplos experimentais, não medições de redes brasileiras nem requisitos certificados. Verificar o RTT efetivo da emulação e repetir tarefas locais e remotas.

Medir taxa de conclusão, tempo, volume transferido e recuperação após interrupções. Separar funcionalidades do sistema operacional das capacidades dos aplicativos e serviços externos. O sistema não elimina a latência física ou as restrições da rede.

### 6.4. Segurança e privacidade

Verificar suporte de atualizações, integridade das imagens, inventário de componentes e licenças, configuração de contas, permissões, armazenamento, recuperação e compatibilidade com mecanismos de segurança. Para equipamentos doados, definir procedimento de sanitização verificável e registro de cadeia de custódia; proteger dados dos doadores e beneficiários.

Não encaminhar máquinas com falhas físicas, sem possibilidade razoável de manutenção ou inadequadas às tarefas e à proteção de dados. Aplicar a legislação pertinente, inclusive a LGPD quando houver tratamento de dados pessoais.

## 7. Avaliação social e econômica

Propor estudo piloto voluntário com OSCs de perfis diversos. Diagnosticar previamente tarefas, conectividade, acessibilidade, competências, suporte e necessidades de segurança. Acompanhar utilização após 30, 90 e 180 dias. Informar consentimento, minimização de dados, regras de retenção e avaliação ética aplicável; publicar apenas dados agregados ou adequadamente anonimizados.

| Dimensão | Indicador proposto |
| --- | --- |
| Infraestrutura | Equipamentos avaliados, aptos, instalados e efetivamente utilizados |
| Adequação | Percentual de tarefas institucionais concluídas |
| Continuidade | Taxa de equipamentos ativos e tempo de indisponibilidade |
| Formação | Competências demonstradas em tarefas antes/depois |
| Acessibilidade | Barreiras relatadas e resolvidas |
| Autonomia | Capacidade de realizar tarefas e administrar recursos com o suporte necessário |
| Economia | Custo total por posto funcional e período |
| Ambiente | Tempo adicional de serviço e destinação documentada |

O custo total de propriedade (TCO) deve incluir aquisição ou recebimento, triagem, transporte, reparos, instalação, treinamento, energia, suporte, substituições e destinação. Software livre não equivale a custo operacional zero.

Comparações antes/depois sem grupo de comparação não estabelecem causalidade. Registrar fatores de confusão, perdas de acompanhamento, viés de seleção e limitações de generalização. A participação das instituições na escolha da tecnologia deve ser respeitada.

## 8. Relação com políticas públicas

A Lei 12.305/2010 estabelece a ordem de prioridade para a gestão de resíduos, incluindo prevenção, redução e reutilização [8]. A Lei 14.479/2022 institui a Política Nacional de Desfazimento e Recondicionamento de Equipamentos Eletroeletrônicos e dispõe sobre o Programa Computadores para Inclusão [9].

O projeto tem convergência temática com os ODS 4, 9, 10, 12 e 17 [10]. A menção não implica adesão institucional, parceria pública, certificação ou cumprimento comprovado de metas.

## 9. Transparência e critérios de comunicação

| Alegação | Classificação atual | Condição para afirmação de resultado |
| --- | --- | --- |
| Distribuição GNU/Linux com código próprio MIT | Documentada | Manter repositório e licenciamento verificáveis |
| Orientação ao terceiro setor e à economia circular | Propósito institucional | Não confundir intenção com impacto |
| Leveza e compatibilidade física | Hipótese e meta de engenharia | Publicar benchmarks e matriz física |
| Redução de consumo de energia | Não demonstrada | Ensaios comparativos por tarefa |
| Redução de resíduos ou emissões | Não demonstrada | ACV, inventário e contrafactual |
| Redução de custos | Não demonstrada | TCO em condições comparáveis |
| Inclusão digital efetiva | Não demonstrada | Avaliação de campo multidimensional |

Publicar novas evidências vinculadas à versão analisada, com métodos e dados suficientes para revisão. O manifesto declara valores e compromissos; o white paper distingue fatos documentados, hipóteses e protocolos. Não há resultados inventados nem alegações de superioridade.

## 10. Referências

1. ITU. *Global Connectivity Report 2025*. https://www.itu.int/itu-d/reports/statistics/global-connectivity-report-2025/
2. CGI.br / NIC.br / Cetic.br. *TIC Organizações Sem Fins Lucrativos*. https://cetic.br/pt/pesquisa/osfil/
3. ITU / UNITAR. *The Global E-waste Monitor 2024*. https://ewastemonitor.info/the-global-e-waste-monitor-2024/
4. *Resource and environmental impacts of using second-hand laptop computers: A case study of commercial reuse*. Waste Management, 2019. https://www.sciencedirect.com/science/article/pii/S0956053X19301825
5. ISO 14040:2006. *Environmental management — Life cycle assessment — Principles and framework*. https://www.iso.org/standard/37456.html
6. ISO 14044:2006. *Environmental management — Life cycle assessment — Requirements and guidelines*. https://www.iso.org/standard/38498.html
7. Projeto GNU. *The GNU Operating System and the Free Software Movement*. https://www.gnu.org/
8. Brasil. Lei nº 12.305, de 2 de agosto de 2010. https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2010/lei/l12305.htm
9. Brasil. Lei nº 14.479, de 21 de dezembro de 2022. https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/lei/l14479.htm
10. Nações Unidas. *Sustainable Development Goals*. https://sdgs.un.org/goals

Fontes consultadas em 08/12/2026. Os documentos externos fundamentam a proposta e o método, não certificam os resultados do ANNiOS.

---

[Manifesto institucional](../MANIFESTO.md) · [Código-fonte e downloads](../README.md) · [Contribuições](../CONTRIBUTING.md)
