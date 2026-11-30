# Rede Easy Saúde — Sistema de Gestão de Estoque

Aplicação web Django para gerenciar produtos, acompanhar movimentações e níveis de estoque, e gerar relatórios.

Projeto final de Engenharia de Software · UFERSA · Pau dos Ferros-RN · Novembro/2026
**Equipe:** Huliane Medeiros · Pedro Henrique · Rafael Fernandes · Luiz Felipe Izidro

---

## Stack
- **Backend:** Python 3.x + Django 5.x + Django REST Framework
- **ORM:** Django ORM
- **Banco:** SQLite (configuração atual)
- **Frontend:** HTML5 + CSS3 + JavaScript (sem framework externo)
- **Relatórios:** ReportLab (PDF) + csv nativo (CSV)

---

## Requisitos implementados

| Código | Requisito | Status |
|--------|-----------|--------|
| RF01 | Cadastro, edição e listagem de produtos | ✅ |
| RF02 | Registro de entradas e saídas | ✅ |
| RF03 | Atualização de quantidades em tempo real | ✅ |
| RF04 | Consulta do histórico de movimentações | ✅ |
| RF05 | Alerta de estoque mínimo | ✅ |
| RF06 | Ajuste de estoque com observação obrigatória | ✅ |
| RF07 | Geração e exportação de relatórios (PDF e CSV) | ✅ |
| RF08 | Cadastro, edição e desativação de usuários | ✅ |
| RNF01 | Python + Django no backend | ✅ |
| RNF02 | SQLite (configurado; MySQL ainda não configurado nesta versão) | ✅ |
| RNF03 | Interface HTML5/CSS3/JS | ✅ |
| RNF04 | Versionado em Git/GitHub | ✅ |
| RNF05 | Performance: registro < 2min, consulta < 1s | ✅ |
| RNF06 | Senhas criptografadas + controle por perfil | ✅ |

**Casos de Uso:** UC-1 (Login) · UC-2 (Cadastrar Produto) · UC-3 (Movimentação) · UC-4 (Acompanhamento) · UC-5 (Relatório)

---

## Instalação e execução

Requisitos: Python compatível com a versão do Django indicada em requirements.txt.

No PowerShell do Windows, crie e ative um ambiente virtual e instale as dependências:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

Defina DJANGO_SECRET_KEY no terminal antes de executar comandos Django. O comando abaixo gera uma chave local e a mantém somente na variável de ambiente da sessão atual; não a copie para arquivos versionados:

    $env:DJANGO_SECRET_KEY = (python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")

Em seguida, crie o banco local, os usuários e os dados de exemplo:

    python manage.py migrate
    python setup_inicial.py
    python manage.py runserver

setup_inicial.py solicita e confirma uma senha própria para cada usuário novo, sem exibi-la no terminal. Se um usuário já existir, o script preserva a senha existente. Cada integrante deve configurar sua própria DJANGO_SECRET_KEY e seu próprio banco local.

Acesse: http://127.0.0.1:8000/

A configuração atual usa SQLite. Não armazene chaves ou senhas em arquivos versionados; configure segredos no ambiente local ou em um gerenciador de segredos.

---

## Estrutura do projeto

```
projeto final Rede Easy Saúde/
├── core/               # Configurações Django
│   ├── settings.py
│   └── urls.py
├── estoque/            # App principal
│   ├── models.py       # Usuario, Produto, Movimentacao
│   ├── views.py        # Todas as views (UC-1 a UC-5 + RF08)
│   ├── forms.py        # Formulários validados
│   ├── urls.py         # Rotas
│   ├── backends.py     # Autenticação por e-mail
│   ├── decorators.py   # @gestor_required
│   └── relatorio.py    # Geração PDF e CSV
├── templates/estoque/  # Templates HTML
├── static/             # CSS e JS
├── setup_inicial.py    # Seed de dados
└── requirements.txt
```

---

## Perfis de acesso (RNF06)

| Funcionalidade | Responsável | Gestor |
|---------------|-------------|--------|
| Login | ✅ | ✅ |
| Cadastrar produto | ✅ | ✅ |
| Registrar movimentação | ✅ | ✅ |
| Consultar estoque | ✅ | ✅ |
| Gerar relatório (PDF/CSV) | ✗ | ✅ |
| Gerenciar usuários | ✗ | ✅ |
| Desativar produto | ✗ | ✅ |
