# Backlog consolidado / Rede Easy Saúde

## Critério de reconstrução

O repositório não contém um backlog original, registro de prioridades ou documento de requisitos datado. Portanto, as histórias abaixo foram consolidadas a partir do comportamento e das referências encontradas no código atual; não afirmam que esses textos, prioridades ou critérios existiam em etapas anteriores. Os identificadores `US-01` a `US-08` e as prioridades são uma organização documental criada para esta entrega. As prioridades são sugestões para ordenação do escopo, não prioridades históricas. “Implementado” significa que há evidência correspondente no código, não que a funcionalidade tenha sido executada nesta revisão.

| ID | História de usuário | Prioridade documental | Status no código | Evidências |
|---|---|---:|---|---|
| US-01 | Como usuário, quero entrar com e-mail e senha para acessar as funções permitidas ao meu perfil. | P1 | Implementado | [Login e rotas protegidas](../estoque/views.py#L25), [backend por e-mail](../estoque/backends.py#L5), [testes de autenticação](../estoque/tests.py#L96) |
| US-02 | Como responsável pelo estoque, quero cadastrar, localizar, consultar e editar produtos para manter o catálogo atualizado. | P1 | Implementado | [Formulário de produto](../estoque/forms.py#L29), [views de produtos](../estoque/views.py#L93), [modelo Produto](../estoque/models.py#L80) |
| US-03 | Como responsável pelo estoque, quero registrar entradas e saídas para manter o saldo atual e um histórico associado ao usuário. | P1 | Implementado | [View de movimentação](../estoque/views.py#L187), [regra transacional](../estoque/models.py#L200), [testes de integridade](../estoque/tests.py#L241) |
| US-04 | Como responsável pelo estoque, quero ajustar o saldo com justificativa para corrigir divergências de inventário de forma rastreável. | P1 | Implementado | [Validação do ajuste](../estoque/forms.py#L85), [modelo Movimentacao](../estoque/models.py#L145), [testes de estoque](../estoque/tests.py#L283) |
| US-05 | Como usuário, quero consultar os saldos e identificar itens no limite mínimo para apoiar reposições. | P1 | Implementado | [Dashboard e alertas](../estoque/views.py#L50), [consulta de estoque](../estoque/views.py#L237), [regra de estoque crítico](../estoque/models.py#L114) |
| US-06 | Como usuário, quero pesquisar o histórico por produto e tipo para localizar movimentações anteriores. | P1 | Implementado | [Listagem e filtros](../estoque/views.py#L218), [rota de movimentações](../estoque/urls.py#L22) |
| US-07 | Como Gestor, quero administrar usuários e exportar relatórios filtrados para acompanhar a operação. | P2 | Implementado | [Gestão de usuários e relatórios](../estoque/views.py#L253), [formulário de usuário](../estoque/forms.py#L148), [geração PDF/CSV](../estoque/relatorio.py#L22) |
| US-08 | Como usuário autenticado, quero consultar o saldo de um produto em formato JSON para apoiar atualizações da interface. | P2 | Implementado | [Endpoint de saldo](../estoque/views.py#L393), [rota da API](../estoque/urls.py#L39) |

## Critérios de aceitação derivados do comportamento atual

Os critérios seguintes tornam verificável o escopo observado. Eles não devem ser tratados como transcrição de uma especificação anterior.

### US-01 — Autenticação e perfil

- E-mail e senha válidos iniciam sessão e encaminham o usuário ao painel.
- Credenciais inválidas não autenticam o usuário.
- Páginas protegidas exigem autenticação; funções de gestão são limitadas ao perfil Gestor/superusuário.
- Encerrar sessão é uma operação POST.

### US-02 — Produtos

- Usuário autenticado consegue criar produto com nome e categoria e consultar/editar seus dados.
- SKU pode ser informado ou gerado pelo sistema.
- O saldo inicial, quando informado na criação, deve ser registrado como movimentação de entrada.
- Gestor consegue ativar/desativar produto; produtos desativados não aparecem nas operações correntes.

### US-03 — Entradas e saídas

- Uma entrada aumenta o saldo e cria histórico com produto, quantidade, usuário, tipo e data/hora.
- Uma saída válida reduz o saldo e registra histórico.
- Saída superior ao saldo disponível é recusada sem alteração parcial.
- Quantidade deve ser positiva; alterações diretas no saldo fora de movimentação são recusadas.

### US-04 — Ajustes

- Ajuste define o novo saldo informado, preservando o registro histórico.
- Ajuste sem observação ou com quantidade inválida é recusado.
- Falha ao persistir a movimentação não deve deixar saldo alterado sem histórico.

### US-05 — Consulta e alertas

- Usuário autenticado consegue pesquisar produtos e consultar saldos.
- Produtos com saldo menor ou igual ao limite mínimo são identificados como críticos.
- O painel apresenta resumos de produtos, movimentações recentes e alertas.

### US-06 — Histórico

- Usuário autenticado consegue consultar movimentações e filtrar por texto de produto/SKU e tipo.
- A listagem é paginada e exibe os registros mais recentes primeiro.

### US-07 — Gestão e relatórios

- Apenas Gestor/superusuário acessa administração de usuários e relatórios.
- Gestor pode criar/editar usuários e ativar/desativar outras contas; não pode desativar a própria conta pela ação de alternância.
- Relatórios podem ser filtrados por período, produto e tipo e exportados em PDF ou CSV.

### US-08 — API de saldo

- Usuário autenticado consulta o saldo de um produto e recebe JSON com identificação, quantidade, limite mínimo e indicação de criticidade.
- Produto inexistente responde como não encontrado; usuário não autenticado não acessa o endpoint.

## Pendências para validação pela equipe

- Recuperar a especificação/backlog original, se existir, e comparar requisitos, IDs, prioridades e critérios com esta consolidação.
- Confirmar com a equipe e com a disciplina as prioridades, os critérios oficiais e a rastreabilidade exigida para a Unidade II.
- Executar a suíte de testes no ambiente de entrega e registrar versão do Python/Django e resultado; este documento não declara aprovação de testes.
- Confirmar se há histórias planejadas que ainda não aparecem no código. Nenhuma funcionalidade futura foi presumida neste backlog.
