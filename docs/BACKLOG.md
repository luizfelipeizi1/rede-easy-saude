# Backlog consolidado / Rede Easy Saúde

## Origem e critério de consolidação

Este backlog foi elaborado com base no documento original da Unidade II, intitulado **Documento de Visão e Escopo, Detalhamento de Casos de Uso e Levantamento de Requisitos**, produzido pela equipe em novembro de 2026.

O material de referência apresenta os requisitos funcionais (RF01 a RF08), os requisitos não funcionais (RNF01 a RNF06), cinco casos de uso detalhados e os artefatos de modelagem do sistema.

A partir desses requisitos e da análise do código-fonte atual, foram organizadas as histórias de usuário apresentadas neste documento, estabelecendo uma relação entre as necessidades inicialmente levantadas e as funcionalidades desenvolvidas na Unidade III.

Os identificadores US-01 em diante, as prioridades P1 e P2 e os critérios de aceitação foram organizados para esta documentação acadêmica. Eles representam uma consolidação do escopo, não uma reprodução literal de um backlog histórico.

O status de cada história foi definido considerando as evidências encontradas na implementação atual. Os requisitos planejados também são apresentados separadamente daqueles efetivamente implementados, evitando confundir o escopo inicial com o resultado do desenvolvimento.

## Quadro de histórias de usuário e rastreabilidade

As histórias de usuário foram organizadas a partir dos requisitos funcionais da Unidade II e das funcionalidades identificadas na implementação da Unidade III. A prioridade apresentada é uma organização documental proposta pela equipe, não uma prioridade histórica.

| ID | História de usuário | Requisito de origem / Caso de uso | Prioridade | Status no código | Evidências |
|---|---|---|---|---|---|
| US-01 | Como usuário, quero entrar com e-mail e senha para acessar as funcionalidades permitidas ao meu perfil. | RNF06 / UC-1 | P1 | Implementado | [Autenticação](../estoque/backends.py), [Views](../estoque/views.py) e [Testes](../estoque/tests.py) |
| US-02 | Como responsável pelo estoque ou Gestor, quero cadastrar, consultar, pesquisar e editar produtos para manter o catálogo atualizado. | RF01 / UC-2 | P1 | Implementado | [ProdutoForm](../estoque/forms.py), [Modelo Produto](../estoque/models.py) e [Views](../estoque/views.py) |
| US-03 | Como responsável pelo estoque, quero registrar entradas e saídas para manter as quantidades disponíveis atualizadas e o histórico de movimentações. | RF02 e RF03 / UC-3 | P1 | Implementado | [Modelo Movimentacao](../estoque/models.py), [Views](../estoque/views.py) e [Testes](../estoque/tests.py) |
| US-04 | Como responsável pelo estoque, quero realizar ajustes com justificativa para corrigir divergências de inventário de forma rastreável. | RF06 / UC-3 | P1 | Implementado | [Formulário de movimentação](../estoque/forms.py), [Modelo Movimentacao](../estoque/models.py) e [Testes](../estoque/tests.py) |
| US-05 | Como usuário, quero consultar os saldos e identificar produtos em alerta quando atingirem o limite mínimo para apoiar as reposições. | RF05 / UC-4 | P1 | Implementado | [Views](../estoque/views.py), [Context Processor](../estoque/context_processors.py) e [Dashboard](../templates/estoque/dashboard.html) |
| US-06 | Como usuário, quero consultar e pesquisar o histórico de movimentações para localizar operações realizadas anteriormente. | RF04 / UC-4 | P1 | Implementado | [Views](../estoque/views.py), [Rotas](../estoque/urls.py) e [Histórico](../templates/estoque/movimentacao_list.html) |
| US-07 | Como Gestor, quero cadastrar, editar e desativar usuários para controlar o acesso ao sistema conforme os perfis definidos. | RF08 / Administração do Django | P2 | Implementado | [Views](../estoque/views.py), [Formulários](../estoque/forms.py), [Decorators](../estoque/decorators.py) e [Admin](../estoque/admin.py) |
| US-08 | Como Gestor, quero gerar e exportar relatórios de movimentações por período para acompanhar as operações do estoque. | RF07 / UC-5 | P2 | Implementado | [Views](../estoque/views.py) e [Módulo de relatórios](../estoque/relatorio.py) |
| US-09 | Como usuário autenticado, quero consultar o saldo de um produto por meio de uma resposta JSON para apoiar consultas da interface. | Funcionalidade identificada na implementação, sem requisito original específico | P2 | Implementado | [Endpoint de saldo](../estoque/views.py) e [Rotas](../estoque/urls.py) |

**Legenda de prioridades:** P1 representa funcionalidades essenciais ao fluxo principal do estoque; P2 representa funcionalidades complementares de administração e consulta.

**Legenda de status:** Implementado indica que existe evidência correspondente no código atual. Esse status não substitui a validação funcional e os testes de aceitação.

## Rastreabilidade dos requisitos não funcionais

Os requisitos não funcionais foram definidos originalmente na Unidade II e analisados em relação às tecnologias e configurações utilizadas na implementação atual.

| Código | Requisito original | Situação atual | Evidência ou observação |
|---|---|---|---|
| RNF01 | O backend deve utilizar Python e Django, oferecendo ORM e autenticação. | Implementado | Utilização do Django, Django ORM e sistema de autenticação. |
| RNF02 | O sistema deve armazenar os dados em banco relacional MySQL. | Adaptado | A implementação atual utiliza SQLite. O MySQL não está configurado no projeto. |
| RNF03 | A interface deve utilizar HTML5, CSS3 e JavaScript. | Implementado | Templates Django, folhas de estilo CSS e scripts JavaScript. |
| RNF04 | O código-fonte deve ser versionado com Git e GitHub. | Implementado | Repositório do projeto disponível no GitHub. |
| RNF05 | O registro de entradas e saídas deve ocorrer em até 2 minutos e as consultas aos relatórios devem ser exibidas em até 1 segundo. | Não validado | São metas definidas na Unidade II. Não há medições de desempenho documentadas que comprovem seu atendimento. |
| RNF06 | As senhas devem ser armazenadas de forma protegida e o acesso deve respeitar os perfis Gestor e Responsável pelo Estoque. | Implementado | Hash de senhas, autenticação e controle de permissões por perfil. |

**Observação:** a situação dos requisitos representa a análise da implementação atual. O RNF02 registra uma adaptação tecnológica em relação ao planejamento inicial. O RNF05 depende de testes específicos de desempenho para ser validado.

## Critérios de aceitação derivados do comportamento atual

Os critérios de aceitação apresentados a seguir foram definidos a partir dos requisitos da Unidade II e do comportamento identificado na implementação da Unidade III. Eles servem como referência para verificar as funcionalidades do sistema e não representam uma transcrição literal de uma especificação anterior.

### US-01 — Autenticação e perfil

- E-mail e senha válidos iniciam uma sessão e permitem o acesso ao painel.
- Credenciais inválidas não autenticam o usuário.
- Páginas protegidas exigem autenticação.
- Funcionalidades administrativas e de gestão são restritas ao perfil Gestor, conforme as permissões implementadas.
- O encerramento da sessão é realizado por uma operação POST.

### US-02 — Cadastro e gerenciamento de produtos

- Usuário autenticado consegue cadastrar produtos informando nome, categoria e quantidade inicial.
- O código SKU pode ser informado ou gerado automaticamente pelo sistema.
- O saldo inicial é registrado de acordo com as regras de movimentação implementadas.
- Usuário autorizado consegue consultar e editar informações dos produtos.
- Gestor consegue ativar e desativar produtos.
- Produtos desativados não devem aparecer nas operações correntes de estoque.

### US-03 — Registro de entradas e saídas

- Uma entrada aumenta o saldo do produto e registra a movimentação com identificação do produto, quantidade, usuário e data/hora.
- Uma saída válida reduz o saldo disponível e registra o histórico correspondente.
- Saídas superiores à quantidade disponível são recusadas.
- A quantidade informada deve ser positiva.
- A alteração do saldo e o registro da movimentação devem ocorrer de forma consistente, evitando atualização parcial.

### US-04 — Ajustes de estoque

- O usuário autorizado consegue registrar ajustes de quantidade.
- O ajuste atualiza o saldo para o valor informado, conforme a regra implementada.
- Toda operação de ajuste deve possuir uma observação justificativa.
- Ajustes com quantidade inválida ou sem justificativa são recusados.
- Falhas na gravação da movimentação não devem deixar o saldo atualizado sem o respectivo histórico.

### US-05 — Consulta e alertas de estoque

- Usuário autenticado consegue pesquisar produtos e consultar suas quantidades disponíveis.
- Produtos com quantidade disponível menor ou igual ao limite mínimo são identificados como produtos em alerta.
- O sistema apresenta indicadores de alertas de estoque mínimo.
- O usuário consegue acessar a área de acompanhamento para consultar os produtos que necessitam de reposição.
- As informações de alerta são atualizadas conforme as movimentações registradas.

### US-06 — Histórico de movimentações

- Usuário autenticado consegue consultar o histórico de movimentações.
- A pesquisa permite localizar operações por nome do produto ou código SKU.
- O usuário consegue filtrar as movimentações por tipo: Entrada, Saída ou Ajuste.
- Os registros apresentam data/hora, produto, quantidade, usuário responsável e observação.
- A listagem apresenta os registros mais recentes primeiro, conforme a consulta implementada.

### US-07 — Gerenciamento de usuários

- Apenas Gestor ou superusuário autorizado consegue acessar as funcionalidades de gerenciamento de usuários.
- O Gestor consegue cadastrar e editar usuários.
- O Gestor consegue ativar ou desativar contas de outros usuários.
- As permissões dos usuários respeitam os perfis Gestor e Responsável pelo Estoque.
- O Gestor não consegue desativar a própria conta pela funcionalidade de alternância de status.

### US-08 — Geração e exportação de relatórios

- Apenas Gestor autorizado consegue acessar a funcionalidade de relatórios.
- O Gestor consegue consultar movimentações por período.
- Os filtros disponíveis permitem selecionar os parâmetros de consulta implementados, como período, produto e tipo de movimentação.
- O sistema permite exportar relatórios em PDF e CSV.
- Os relatórios apresentam informações de produtos e movimentações para os critérios selecionados, o sistema informa a ausência de resultados.

### US-09 — API de consulta de saldo

Usuário autenticado consegue consultar o saldo de um produto pelo endpoint disponibilizado.

A resposta apresenta dados de identificação do produto, quantidade atual, limite mínimo e indicação de alerta.

A consulta a um produto inexistente retorna uma resposta de não encontrado.

Usuários não autenticados não conseguem acessar o endpoint protegido.

Rastreabilidade e validação dos testes

Os critérios apresentados podem ser relacionados aos requisitos funcionais da Unidade II e às evidências de implementação encontradas no código atual.

A suíte automatizada está localizada em estoque/tests.py. Na última execução registrada no ambiente local de desenvolvimento, foram identificados e executados 26 testes, todos aprovados.

Esse resultado representa uma validação da suíte naquele ambiente e não constitui comprovação de atendimento às metas de desempenho previstas no RNF05.

## Pendências para validação pela equipe

Confirmar com a equipe e com a disciplina as prioridades documentais P1 e P2, uma vez que elas representam uma organização do escopo realizada para esta entrega.

Validar formalmente com os interessados os critérios de aceitação, especialmente campos obrigatórios, unicidade do SKU, permissões dos perfis, regras de ajuste e formatos de exportação.

Registrar a versão do Python, a versão do Django, a data e os resultados da execução dos testes no ambiente de entrega.

Realizar medições específicas para verificar as metas de desempenho estabelecidas no RNF05.

Confirmar com a equipe se existem funcionalidades planejadas na Unidade III que ainda não foram representadas neste backlog.

O backlog apresenta a relação entre os requisitos inicialmente levantados, os casos de uso e as funcionalidades identificadas na implementação atual. Funcionalidades futuras não comprovadas pelo código não foram classificadas como implementadas.

