# Rede Easy Saúde / Sistema de Gestão de Estoque

Projeto acadêmico da disciplina PEX0162 / Engenharia de Software, da Universidade Federal Rural do Semi-Árido (UFERSA), campus Pau dos Ferros.

## Objetivo

Oferecer uma aplicação web para registrar e acompanhar produtos e movimentações de estoque em uma unidade de saúde, mantendo saldo, histórico e alertas de reposição em um único sistema.

## Problema

O controle manual ou disperso de materiais dificulta identificar saldos, rastrear entradas e saídas e perceber itens abaixo do mínimo. O sistema busca apoiar essas tarefas com cadastro centralizado, histórico associado a usuário e consulta de estoque. Esta descrição registra o problema atendido pelo produto; não substitui um levantamento original de requisitos, que não está disponível no repositório.

## Principais funcionalidades

- Autenticação por e-mail e senha, com perfis de Responsável e Gestor.
- Cadastro, edição, busca, consulta e desativação de produtos; geração automática de SKU quando não informado.
- Registro de entradas, saídas e ajustes, com usuário, data/hora e observação; ajustes exigem justificativa.
- Atualização do saldo junto com o registro da movimentação e bloqueio de saídas acima do saldo disponível.
- Consulta do estoque, pesquisa por produto/SKU, alertas de estoque mínimo e painel com resumos.
- Histórico pesquisável de movimentações.
- Administração de usuários por Gestores e exportação de relatórios de movimentações em PDF e CSV.
- Endpoint autenticado para consulta do saldo de um produto.

O cadastro de produto e os relatórios operam com informações de identificação, quantidades e movimentações, conforme o comportamento atual do sistema.

## Tecnologias

- Python 3.x e Django 5.2 ou superior.
- Django REST Framework listado nas dependências; o endpoint de saldo atual retorna JSON pelo Django.
- SQLite como banco configurado atualmente; `mysqlclient` também consta em `requirements.txt`, mas não há configuração de MySQL em `core/settings.py`.
- Templates Django, HTML, CSS e JavaScript sem framework de frontend.
- ReportLab para PDF e biblioteca padrão `csv` para CSV.
- Git e GitHub para versionamento.

## Estrutura do projeto

```text
.
├── core/                   # Configurações, URLs e pontos de entrada WSGI/ASGI
├── docs/                   # Arquitetura, backlog e evolução acadêmica
├── estoque/                # Aplicação Django: modelos, formulários, views e regras
│   └── migrations/         # Histórico de migrações do banco
├── static/                 # CSS e JavaScript
├── templates/              # Templates HTML Django
│   └── estoque/
├── manage.py               # CLI do Django
├── requirements.txt        # Dependências Python
└── setup_inicial.py        # Criação interativa de usuários e dados de exemplo
```

## Arquitetura geral

Aplicação Django monolítica organizada em um projeto (`core`) e um app de domínio (`estoque`). As views autenticam e validam as requisições, os formulários validam entradas, os modelos encapsulam regras de estoque e o ORM persiste os dados no SQLite. A interface é renderizada por templates Django; CSS e JavaScript ficam em `static/`. As rotas estão em `core/urls.py` e `estoque/urls.py`.

O fluxo de movimentação aplica a alteração do saldo e grava seu histórico na mesma transação. O desenho, componentes e limites conhecidos estão em [docs/ARQUITETURA.md](docs/ARQUITETURA.md).

## Instalação e execução local

Requisitos: Python compatível com Django 5.2+. No PowerShell do Windows, na pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = (python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
python manage.py migrate
python setup_inicial.py
python manage.py runserver
```

`setup_inicial.py` solicita senhas próprias, confirma-as sem exibi-las e preserva a senha de contas que já existam. Use uma chave secreta local e não a registre em arquivos versionados. Acesse `http://127.0.0.1:8000/`; esse endereço serve apenas para execução na própria máquina e não é um protótipo público.

## Protótipo navegável

O Rede Easy Saúde possui uma aplicação web funcional, executada localmente no ambiente de desenvolvimento da equipe.

Para acessar o sistema, é necessário configurar o ambiente Python, instalar as dependências e iniciar o servidor Django por meio do arquivo `Iniciar Sistema.bat` ou pelo terminal.

Após a inicialização, a aplicação fica disponível no endereço:

`http://127.0.0.1:8000/`

**Observação:** o sistema não possui hospedagem pública nesta etapa. O endereço informado é local e pode ser acessado somente no computador em que o servidor estiver sendo executado.

## Documentação acadêmica

- [Arquitetura](docs/ARQUITETURA.md)
- [Backlog consolidado a partir do código](docs/BACKLOG.md)
- [Evolução do projeto](docs/EVOLUCAO.md)

## Evolução a partir da Unidade II

A Unidade II foi responsável pelo levantamento inicial dos requisitos, definição da visão e do escopo do sistema, detalhamento dos casos de uso e elaboração dos modelos de dados e diagramas.

O documento original da Unidade II, intitulado **Documento de Visão e Escopo, Detalhamento de Casos de Uso e Levantamento de Requisitos**, elaborado em novembro de 2026, reúne os principais artefatos produzidos pela equipe durante essa etapa.

Entre os materiais desenvolvidos estão:

- Documento de Visão e Escopo, com a contextualização do problema, objetivos de negócio, métricas de sucesso, riscos e limitações.
- Levantamento de requisitos funcionais e não funcionais (RF01 a RF08 e RNF01 a RNF06).
- Detalhamento de cinco casos de uso: Fazer Login, Cadastrar Produto, Registrar Movimentação, Consultar Acompanhamento de Estoque e Gerar Relatório de Movimentações.
- Levantamento de informações por meio de reuniões e análise dos procedimentos de estoque.
- Diagrama de Classes.
- Diagrama Entidade-Relacionamento (DER).
- Diagrama de Casos de Uso.

Na Unidade III, esses artefatos serviram como referência para a evolução da proposta em uma aplicação web funcional, com implementação das funcionalidades de gerenciamento de produtos, movimentações de estoque, autenticação, acompanhamento e geração de relatórios.

A documentação atual relaciona os requisitos inicialmente levantados às funcionalidades desenvolvidas, identificando o que foi implementado, parcialmente implementado ou permanece como melhoria futura.

Também foram registradas as diferenças entre o planejamento inicial e as decisões adotadas durante a implementação, mantendo a rastreabilidade da evolução do projeto.

### Adaptações realizadas durante a implementação

Durante o desenvolvimento, algumas decisões técnicas foram ajustadas em relação ao planejamento inicial. Um exemplo é a tecnologia de banco de dados: a proposta da Unidade II previa MySQL, enquanto a implementação atual utiliza SQLite para armazenamento local.

Essas adaptações fazem parte da evolução do projeto e são documentadas para manter a transparência entre os requisitos originais, as decisões técnicas e a solução efetivamente desenvolvida.

## Integrantes e responsabilidades

- **Luiz Felipe Izidro da Silva** (GitHub e testes)
- **Pedro Henrique Duarte de Andrade** (Backend e levantamento de requisitos)
- **Rafael Fernandes da Costa** (Banco de dados e interface)

## Status atual do desenvolvimento

O Rede Easy Saúde possui os principais fluxos da aplicação implementados, incluindo autenticação de usuários, cadastro e gerenciamento de produtos, registro de entradas, saídas e ajustes de estoque, atualização automática das quantidades, acompanhamento dos níveis de estoque, alertas de reposição, histórico de movimentações e geração de relatórios em PDF e CSV.

A aplicação utiliza Python e Django no backend, HTML5, CSS3 e JavaScript na interface, com armazenamento de dados em SQLite. O sistema conta com controle de acesso por perfil de usuário (Gestor e Responsável pelo Estoque), além de validações para garantir a integridade das movimentações.

O projeto possui uma suíte de testes automatizados em `estoque/tests.py`. Na validação da versão local de desenvolvimento, foram executados 26 testes, todos aprovados.

A documentação também contempla os artefatos desenvolvidos na Unidade II, incluindo o documento de visão e escopo, levantamento de requisitos funcionais e não funcionais, detalhamento dos casos de uso e diagramas de modelagem. Esses materiais foram utilizados como referência para acompanhar a evolução dos requisitos até a implementação da aplicação na Unidade III.

Atualmente, o sistema está disponível para execução local por meio do servidor Django, utilizando o arquivo `Iniciar Sistema.bat` ou os comandos de execução pelo terminal. Ainda não possui hospedagem pública, sendo necessário iniciar o servidor no computador para acessar a aplicação.

## Dados de produto e relatórios

O cadastro e a edição de produtos não incluem valores monetários. Os relatórios PDF e CSV continuam apresentando produtos, quantidades e histórico de movimentações, sem cálculos de valores financeiros.
