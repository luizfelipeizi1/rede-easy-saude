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

**Pendente:** não foi localizado um endereço público de protótipo ou implantação navegável nos arquivos e referências disponíveis do projeto. A equipe precisa publicar a aplicação e registrar aqui a URL pública. O endereço local acima não é acessível externamente.

## Documentação acadêmica

- [Arquitetura](docs/ARQUITETURA.md)
- [Backlog consolidado a partir do código](docs/BACKLOG.md)
- [Evolução do projeto](docs/EVOLUCAO.md)

Os requisitos originais e os artefatos específicos da Unidade II não foram localizados. Os documentos indicam explicitamente onde o histórico não pode ser confirmado.

## Integrantes e responsabilidades

- **Luiz Felipe Izidro da Silva** (GitHub e testes)
- **Pedro Henrique Duarte de Andrade** (Backend e levantamento de requisitos)
- **Rafael Fernandes da Costa** (Banco de dados e interface)

## Status atual do desenvolvimento

Os fluxos centrais de autenticação, produtos, movimentações, consulta de estoque, usuários e relatórios estão implementados no código. Há testes automatizados em `estoque/tests.py`, mas a execução deles não foi aferida nesta revisão documental. O projeto está configurado para execução local com SQLite; não foi localizada publicação pública do sistema. O backlog original, os requisitos anteriores e a URL pública do protótipo permanecem pendentes de confirmação pela equipe.

## Dados de produto e relatórios

O cadastro e a edição de produtos não incluem valores monetários. Os relatórios PDF e CSV continuam apresentando produtos, quantidades e histórico de movimentações, sem cálculos de valores financeiros.
