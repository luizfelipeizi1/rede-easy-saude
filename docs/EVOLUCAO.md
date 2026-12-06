# Evolução do Projeto / Rede Easy Saúde

## 1. Introdução

O projeto Rede Easy Saúde foi desenvolvido com o objetivo de oferecer uma solução informatizada para o gerenciamento de estoque em uma unidade de saúde, permitindo centralizar o cadastro de produtos, registrar movimentações, acompanhar quantidades disponíveis e identificar necessidades de reposição.

Sua evolução foi organizada em etapas, partindo do levantamento inicial de necessidades e definição dos requisitos até a implementação de uma aplicação web utilizando Python e Django.

Este documento apresenta a trajetória do projeto, relacionando os artefatos produzidos na Unidade II às funcionalidades e decisões técnicas desenvolvidas na Unidade III.

## 2. Unidade II — Levantamento e planejamento

A Unidade II teve como principal resultado a elaboração do documento **Documento de Visão e Escopo, Detalhamento de Casos de Uso e Levantamento de Requisitos**, produzido pela equipe em novembro de 2026.

Esse documento reuniu a visão inicial do sistema, os objetivos de negócio, o escopo, os requisitos funcionais e não funcionais, os casos de uso e os modelos de dados.

### 2.1 Identificação do problema

O levantamento inicial identificou dificuldades relacionadas ao controle manual e à falta de padronização dos registros de entrada e saída de mercadorias.

Entre os problemas identificados estavam:

- Lentidão na consulta e atualização das quantidades disponíveis.
- Dificuldade para acompanhar entradas e saídas.
- Falta de padronização nos registros de estoque.
- Possibilidade de erros na atualização dos saldos.
- Dificuldade para identificar produtos com quantidade abaixo do limite mínimo.

A partir desse cenário, foi identificada a oportunidade de desenvolver um sistema centralizado para organizar as informações e melhorar o acompanhamento das operações de estoque.

### 2.2 Objetivos de negócio

Foram definidos três objetivos principais:

| Identificador | Objetivo |
|---|---|
| ON-1 | Mitigar falhas operacionais no fluxo de gerenciamento de estoque. |
| ON-2 | Padronizar os registros de entradas, saídas e movimentações de produtos. |
| ON-3 | Reduzir a lentidão no controle de estoque e os erros na atualização das quantidades disponíveis. |

Também foram estabelecidas métricas de sucesso:

- MS-1: permitir que o registro de uma entrada ou saída seja realizado em até dois minutos.
- MS-2: permitir que consultas aos relatórios de movimentação sejam carregadas em até um segundo, conforme a proposta inicial.

Essas métricas representam metas definidas na Unidade II. Não devem ser interpretadas como resultados de desempenho comprovados sem medições específicas.

### 2.3 Levantamento de requisitos

O documento da Unidade II estabeleceu oito requisitos funcionais e seis requisitos não funcionais.

**Requisitos funcionais**

| Código | Descrição |
|---|---|
| RF01 | Permitir cadastro, edição e listagem de produtos. |
| RF02 | Registrar entradas e saídas de mercadorias. |
| RF03 | Atualizar as quantidades disponíveis a cada movimentação. |
| RF04 | Disponibilizar o histórico de movimentações para consulta. |
| RF05 | Alertar quando a quantidade disponível atingir ou ficar abaixo do limite mínimo. |
| RF06 | Permitir ajustes de estoque com registro do motivo na observação. |
| RF07 | Gerar e exportar relatórios de movimentações por período. |
| RF08 | Permitir que o Gestor cadastre, edite e desative usuários. |

**Requisitos não funcionais**

| Código | Descrição |
|---|---|
| RNF01 | Utilização de Python e Django no backend, com ORM e autenticação. |
| RNF02 | Utilização de banco de dados relacional MySQL. |
| RNF03 | Desenvolvimento da interface com HTML5, CSS3 e JavaScript. |
| RNF04 | Versionamento do código utilizando Git e GitHub. |
| RNF05 | Atendimento às metas de desempenho definidas para registros e consultas de relatórios. |
| RNF06 | Proteção das senhas e controle de acesso conforme os perfis Gestor e Responsável pelo Estoque. |

Os requisitos foram utilizados como referência para organizar as funcionalidades e orientar o desenvolvimento da aplicação.

### 2.4 Levantamento de informações e reuniões

O levantamento de requisitos contemplou a análise do procedimento de estoque, a elaboração de perguntas e a identificação das necessidades dos interessados.

Na primeira etapa foram discutidas questões relacionadas ao registro de produtos, às informações necessárias para consulta, aos problemas no fechamento das quantidades e à responsabilidade pelo acesso ao sistema.

Também foi prevista a análise do ambiente de armazenamento para compreender o fluxo de entrada e saída dos materiais.

Na segunda etapa, foram discutidos três aspectos importantes:

- Pesquisa de produtos pelo nome ou código SKU.
- Identificação do usuário responsável por cada movimentação, com registro de data e horário.
- Definição de limites mínimos e emissão de alertas de reposição.

O documento também registra pontos que precisavam de confirmação com os interessados, como campos obrigatórios, unicidade do SKU, permissões dos perfis, justificativas para ajustes e formatos de exportação.

### 2.5 Casos de uso definidos

Foram documentados cinco casos de uso principais:

| Identificador | Caso de uso | Ator principal |
|---|---|---|
| UC-1 | Fazer Login | Gestor e Responsável pelo Estoque |
| UC-2 | Cadastrar Produto | Gestor e Responsável pelo Estoque |
| UC-3 | Registrar Movimentação (Entrada/Saída/Ajuste) | Responsável pelo Estoque |
| UC-4 | Consultar Acompanhamento de Estoque | Gestor |
| UC-5 | Gerar Relatório de Movimentações | Gestor |

Esses casos de uso orientaram a organização das funcionalidades e dos fluxos principais da aplicação.

### 2.6 Modelagem do sistema

A Unidade II também contemplou três artefatos de modelagem:

- Diagrama de Classes, representando as entidades e seus relacionamentos.
- Diagrama Entidade-Relacionamento (DER), apresentando a estrutura de dados inicialmente proposta.
- Diagrama de Casos de Uso, representando as interações entre Gestor, Responsável pelo Estoque e o sistema.

Esses modelos serviram como referência para a estruturação da aplicação e para a implementação das entidades e regras de negócio.

## 3. Unidade III — Desenvolvimento e implementação

Na Unidade III, o planejamento passou a ser materializado em uma aplicação web funcional.

A implementação foi organizada utilizando Django, com separação entre configurações do projeto, aplicação de domínio, modelos, formulários, views, templates e arquivos estáticos.

### 3.1 Implementação das funcionalidades

As funcionalidades desenvolvidas estão relacionadas aos requisitos estabelecidos anteriormente:

| Requisito | Implementação observada |
|---|---|
| RF01 | Cadastro, consulta, pesquisa e edição de produtos. |
| RF02 | Registro de entradas e saídas. |
| RF03 | Atualização do saldo junto ao registro da movimentação. |
| RF04 | Consulta do histórico de movimentações. |
| RF05 | Identificação de produtos em alerta de estoque mínimo. |
| RF06 | Registro de ajustes com justificativa. |
| RF07 | Geração e exportação de relatórios PDF e CSV. |
| RF08 | Gerenciamento de usuários pelo Gestor. |

Também foi implementada a consulta autenticada de saldo por meio de um endpoint que retorna informações em formato JSON.

### 3.2 Implementação da arquitetura

A aplicação foi estruturada em um projeto Django denominado `core` e em um aplicativo de domínio denominado `estoque`.

A organização possibilitou separar as responsabilidades:

- Models: entidades e regras de integridade.
- Forms: validação dos dados recebidos.
- Views: execução dos casos de uso e coordenação das operações.
- URLs: direcionamento das requisições.
- Backends: autenticação por e-mail.
- Decorators: restrições de acesso conforme perfil.
- Templates: apresentação das páginas.
- Static: estilos CSS e comportamentos JavaScript.
- Relatorio: geração dos arquivos PDF e CSV.

Essa estrutura permitiu concentrar as regras de negócio no backend e manter a interface organizada por funcionalidades.

### 3.3 Decisões e adaptações tecnológicas

Durante a implementação, algumas decisões técnicas foram adaptadas em relação ao planejamento inicial.

| Aspecto | Planejamento da Unidade II | Implementação atual |
|---|---|---|
| Backend | Python e Django | Python e Django |
| Banco de dados | MySQL | SQLite |
| Interface | HTML5, CSS3 e JavaScript | HTML5, CSS3 e JavaScript |
| Comunicação | Previsão de utilização do Django REST Framework | Views Django, templates e endpoint JSON utilizando JsonResponse |
| Testes | Previsão de Pytest e Django Test | Suíte de testes Django em `estoque/tests.py` |
| Versionamento | Git e GitHub | Repositório GitHub com histórico de commits |

O MySQL foi previsto no requisito RNF02, mas a configuração atual utiliza SQLite. O Django REST Framework consta nas dependências, porém o endpoint de consulta de saldo identificado utiliza a resposta JSON nativa do Django.

Essas adaptações representam decisões tomadas durante a implementação e devem ser consideradas na avaliação da evolução técnica.

### 3.4 Segurança e integridade

O desenvolvimento também contemplou mecanismos para proteger o acesso e preservar a consistência dos dados.

Entre os recursos implementados estão:

- Autenticação de usuários por e-mail e senha.
- Armazenamento de senhas utilizando hash do Django.
- Controle de permissões para Gestor e Responsável pelo Estoque.
- Proteção de páginas que exigem autenticação.
- Validação das entradas de dados pelos formulários.
- Restrições contra saídas superiores ao saldo disponível.
- Operações de movimentação realizadas de forma transacional.
- Registro do usuário responsável e da data/hora de cada movimentação.

Esses mecanismos contribuem para a integridade do histórico e para a rastreabilidade das operações de estoque.

## 4. Evolução da interface e da experiência de uso

A interface foi desenvolvida com o objetivo de facilitar o acesso às principais operações do sistema.

As telas foram organizadas em áreas de dashboard, acompanhamento, produtos, movimentações e gestão.

Durante a evolução da interface, foram realizados ajustes na apresentação das informações, na organização dos painéis, nos alertas de estoque e na simplificação das telas de cadastro e consulta.

Também foram realizados ajustes de nomenclatura e distribuição dos elementos visuais para reduzir informações repetidas e melhorar a navegação.

## 5. Testes e validação

O projeto possui uma suíte automatizada de testes localizada em `estoque/tests.py`.

Os testes contemplam aspectos como:

- Autenticação e permissões.
- Validação dos formulários.
- Cadastro e edição de produtos.
- Integridade das movimentações.
- Atualização dos saldos.
- Bloqueio de operações inválidas.
- Respostas das funcionalidades do sistema.

Na validação local registrada durante o desenvolvimento, foram executados 26 testes, todos aprovados.

Esse resultado demonstra a aprovação da suíte naquele ambiente e não substitui testes adicionais de desempenho, implantação ou validação com usuários.

## 6. Histórico de desenvolvimento e versionamento

O GitHub foi utilizado para armazenar o código-fonte, acompanhar alterações e organizar a evolução da documentação.

O histórico observado registra os seguintes marcos:

| Data | Commit | Descrição |
|---|---|---|
| 28/11/2026 | `26d2d69` | Criação inicial do repositório. |
| 28/11/2026 | `83cb387` | Inclusão do README inicial. |
| 29/11/2026 | `36e880a` | Versão inicial do Rede Easy Saúde. |
| 30/11/2026 | `67040f1` | Implementação de segurança e integridade do estoque. |
| 30/11/2026 | `71a8dd3` | Integração do histórico local e remoto. |
| 01/12/2026 | `250800f` | Finalização da documentação acadêmica. |
| 05/12/2026 | `32713c4` e `a57a9db` | Atualizações e revisões do README. |
| 05/12/2026 | `078b8ea` e `1b03988` | Atualizações da documentação de arquitetura. |
| 05/12/2026 | `7ffcf02` e `5823fbb` | Revisões do backlog e critérios de aceitação. |
| 05/12/2026 | `b0aed22` | Atualização da apresentação do documento de evolução. |

Os registros acima representam marcos identificados no histórico Git disponível e não substituem a análise dos requisitos ou a comprovação de execução de cada funcionalidade.

## 7. Organização e responsabilidades da equipe

A equipe está organizada conforme as responsabilidades definidas durante o projeto:

- **Luiz Felipe Izidro da Silva:** gestão do GitHub e testes.
- **Pedro Henrique Duarte de Andrade:** backend e levantamento de requisitos.
- **Rafael Fernandes da Costa:** modelagem do banco de dados e interface.

As atividades foram organizadas para contribuir com as diferentes etapas do desenvolvimento e da documentação acadêmica.

## 8. Limitações e oportunidades de evolução

A implementação atual atende aos principais fluxos de gerenciamento de estoque, mas existem pontos que podem ser considerados em futuras evoluções:

- Avaliar a utilização do MySQL para um ambiente de produção compartilhado.
- Realizar testes específicos para comprovar as metas de desempenho do RNF05.
- Revisar as configurações de segurança para uma eventual implantação pública.
- Validar formalmente os requisitos e critérios de aceitação com os interessados.
- Disponibilizar uma versão hospedada para acesso externo.
- Avaliar melhorias de interface e experiência de uso a partir de testes com usuários.

Esses pontos representam oportunidades de evolução e não devem ser confundidos com funcionalidades já implementadas.

## 9. Considerações finais

A evolução do Rede Easy Saúde demonstra a transformação de uma proposta inicial, fundamentada em levantamento de requisitos, visão de negócio, casos de uso e modelagem de dados, em uma aplicação web funcional.

Os artefatos produzidos na Unidade II forneceram a base para organizar o escopo, identificar os interessados e estabelecer os principais comportamentos esperados do sistema.

Na Unidade III, esses elementos foram utilizados como referência para a implementação das funcionalidades, estruturação da arquitetura, definição das regras de negócio, desenvolvimento da interface e organização dos testes.

Dessa forma, o projeto apresenta uma relação entre planejamento, modelagem, implementação, validação e documentação, registrando as adaptações realizadas durante seu desenvolvimento.
