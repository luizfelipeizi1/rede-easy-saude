# Arquitetura / Rede Easy Saúde

## Relação com a modelagem da Unidade II

A arquitetura atual foi desenvolvida tendo como referência os artefatos produzidos na Unidade II, que incluíram o diagrama de classes, o Diagrama Entidade-Relacionamento (DER) e o diagrama de casos de uso.

Os modelos inicialmente propostos foram utilizados como base para a implementação das entidades e regras de negócio no Django ORM.

A relação entre os casos de uso originais e os componentes atuais pode ser observada da seguinte forma:

| Caso de uso original | Componentes atuais relacionados |
|---|---|
| UC-1 — Fazer Login | Backends de autenticação, views e decorators |
| UC-2 — Cadastrar Produto | Model Produto, ProdutoForm e views de produtos |
| UC-3 — Registrar Movimentação | Model Movimentacao, MovimentacaoForm e aplicação transacional |
| UC-4 — Consultar Acompanhamento de Estoque | Views de estoque, consultas ORM e alertas de estoque mínimo |
| UC-5 — Gerar Relatório de Movimentações | Views de relatórios e módulo relatorio.py |

Os diagramas originais devem ser interpretados como registros da modelagem realizada na Unidade II. A estrutura implementada na Unidade III apresenta adaptações decorrentes das decisões técnicas tomadas durante o desenvolvimento.

## Tecnologias

| Camada | Tecnologia/configuração observada |
|---|---|
| Linguagem e framework | Python 3.x; Django 5.2+ (`requirements.txt`) |
| API/dependência | Django REST Framework está instalado; o endpoint de saldo implementado usa `JsonResponse` do Django |
| Persistência | Django ORM e SQLite, configurado em `core/settings.py` |
| Driver adicional | `mysqlclient` está listado, mas não há backend MySQL configurado no projeto atual |
| Interface | Templates Django, HTML, CSS e JavaScript; sem framework frontend |
| Relatórios | ReportLab (PDF) e `csv` da biblioteca padrão (CSV) |
| Imagens | Pillow consta nas dependências; uso funcional específico não foi identificado nesta análise |

## Estrutura de diretórios

```text
.
├── core/
│   ├── settings.py       # Configuração Django, banco, middleware e autenticação
│   ├── urls.py           # Rotas de administração e inclusão das rotas do app
│   ├── asgi.py           # Entrada ASGI
│   └── wsgi.py           # Entrada WSGI
├── docs/                 # Documentação acadêmica
├── estoque/
│   ├── migrations/       # Migrações do schema
│   ├── models.py         # Usuário, produto, movimentação e regras de integridade
│   ├── forms.py          # Formulários e validações de entrada
│   ├── views.py          # Casos de uso HTTP e coordenação do domínio
│   ├── urls.py           # Rotas do app
│   ├── backends.py       # Autenticação por e-mail
│   ├── decorators.py     # Restrição de acesso a Gestores
│   ├── context_processors.py # Dados globais de estoque crítico
│   ├── relatorio.py      # Exportação PDF e CSV
│   ├── admin.py          # Configuração do Django Admin
│   └── tests.py          # Testes automatizados do app
├── templates/
│   ├── base.html         # Estrutura comum de interface
│   └── estoque/          # Telas de login, estoque, produtos e gestão
├── static/
│   ├── css/style.css     # Estilos
│   └── js/main.js        # Comportamentos no navegador
├── manage.py             # Comandos administrativos Django
├── requirements.txt      # Dependências
└── setup_inicial.py      # Inicialização interativa com registros de exemplo
```

## Responsabilidades dos componentes

- `core.settings`: define apps, middleware, templates, locale/timezone, autenticação, segredos por variável de ambiente e SQLite.
- `core.urls`: conecta o admin Django e as rotas de `estoque`.
- `estoque.models`: representa usuários com perfil, produtos e movimentações; concentra validações de saldo, constraints e aplicação transacional das movimentações.
- `estoque.forms`: valida login, cadastro/edição de produtos, movimentações, filtros de relatório e usuários.
- `estoque.views`: aplica autenticação/autorização, consulta o ORM, escolhe formulários/templates e produz respostas HTML, arquivos e JSON.
- `estoque.urls`: associa caminhos HTTP aos casos de uso.
- `estoque.backends` e `estoque.decorators`: autenticam por e-mail e restringem operações de Gestão.
- `estoque.relatorio`: converte movimentações consultadas em PDF ou CSV.
- `templates/` e `static/`: renderizam e estilizam a interface no navegador.
- `estoque.migrations`: versiona alterações do schema aplicado pelo Django.

## Arquitetura Django

O sistema é um monólito web Django com separação por responsabilidades, sem serviços distribuídos identificados. `core` configura a aplicação e delega as rotas ao app `estoque`. As views coordenam requisição, formulários, autenticação, consultas e respostas. A persistência é feita pelo ORM em SQLite. A interface é renderizada no servidor pelos templates, com CSS/JavaScript estáticos. O endpoint de consulta de saldo fornece JSON e exige usuário autenticado.

```mermaid
flowchart LR
    B[Navegador] -->|HTTP| M[Middleware Django]
    M --> U[core.urls / estoque.urls]
    U --> V[Views]
    V --> F[Forms e validação]
    V --> D[Modelos e regras de domínio]
    D --> O[Django ORM]
    O --> DB[(SQLite)]
    V --> T[Templates Django]
    T --> B
    V -->|PDF / CSV / JSON| B
    B --> S[CSS e JavaScript estáticos]
```

## Fluxo de requisições

1. O navegador envia uma requisição HTTP.
2. Middleware Django trata sessão, autenticação, CSRF e mensagens.
3. `core.urls` encaminha a URL a `estoque.urls` (ou ao admin).
4. A view verifica autenticação e, quando aplicável, perfil Gestor; formulários validam dados recebidos.
5. A view consulta ou atualiza os modelos via ORM. Regras de domínio e constraints protegem os dados.
6. O servidor responde com template HTML, redirecionamento, JSON ou arquivo PDF/CSV.

```mermaid
sequenceDiagram
    actor Usuario
    participant Navegador
    participant Django as Middleware e URLconf
    participant View
    participant Form as Formulário
    participant ORM
    participant DB as SQLite
    Usuario->>Navegador: Ação na interface
    Navegador->>Django: Requisição HTTP
    Django->>View: Rota resolvida e sessão carregada
    View->>Form: Validação (quando há dados de formulário)
    Form-->>View: Dados validados ou erros
    View->>ORM: Consulta ou comando
    ORM->>DB: SQL
    DB-->>ORM: Resultado
    ORM-->>View: Modelos/resultado
    View-->>Navegador: HTML, redirecionamento, JSON ou exportação
```

## Fluxo de movimentações

O formulário aceita produto ativo, tipo (`ENTRADA`, `SAIDA` ou `AJUSTE`), quantidade positiva e observação. O ajuste exige observação. A view associa o usuário autenticado e chama `Movimentacao.aplicar()`. O método valida, abre `transaction.atomic()`, carrega o produto com `select_for_update()`, calcula o novo saldo, atualiza o produto e grava a movimentação. Exceções interrompem a transação; uma saída que excede o saldo é rejeitada. Constraints de banco também impedem quantidades e saldos inválidos. A efetividade do bloqueio de linha depende do banco: a configuração atual é SQLite.

```mermaid
flowchart TD
    A[POST de movimentação] --> B{Formulário válido?}
    B -- Não --> E[Exibir erros]
    B -- Sim --> C[Associar usuário autenticado]
    C --> D[Movimentacao.aplicar]
    D --> F[Validar quantidade e observação]
    F --> G[Iniciar transação atômica]
    G --> H[Carregar produto e calcular saldo]
    H --> I{Tipo e saldo permitem operação?}
    I -- Não --> R[Erro; rollback; informar usuário]
    I -- Sim --> J[Atualizar saldo do produto]
    J --> K[Gravar histórico da movimentação]
    K --> L{Gravação concluída?}
    L -- Não --> R
    L -- Sim --> M[Commit e redirecionamento]
```

## Limitações arquiteturais e considerações para evolução

A arquitetura atual atende às necessidades de execução local do Rede Easy Saúde. Entretanto, foram identificados alguns pontos que devem ser considerados em futuras evoluções e em uma eventual implantação em ambiente de produção.

- **Banco de dados:** a aplicação utiliza SQLite na configuração atual. Embora o MySQL tenha sido previsto no requisito RNF02 da Unidade II e seu driver esteja listado nas dependências, sua configuração não faz parte da implementação atual.

- **Segurança para produção:** as configurações `DEBUG=True` e `ALLOWED_HOSTS=['*']`, presentes em `core/settings.py`, são destinadas ao ambiente de desenvolvimento e devem ser revisadas antes de uma implantação pública.

- **Concorrência nas operações:** as movimentações utilizam transações atômicas e `select_for_update()` para proteger a atualização do estoque. Entretanto, o comportamento de bloqueio de registros depende do banco de dados utilizado, devendo ser reavaliado caso a aplicação passe a utilizar MySQL.

- **Implantação:** não foi identificada uma configuração de hospedagem ou disponibilização pública da aplicação. Atualmente, o sistema é executado localmente por meio do servidor Django.

Esses pontos representam oportunidades de evolução arquitetural, especialmente em relação à escalabilidade, à segurança de implantação e à utilização de um banco de dados adequado para ambientes compartilhados.
