
"""
Script de configuração inicial do Sistema de Estoque — Rede Easy Saúde.
Cria usuários padrão, produtos de exemplo e movimentações iniciais.

Execute: python setup_inicial.py
"""

import os
import django
from getpass import getpass
from django.db import transaction

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from estoque.models import Produto, Movimentacao

User = get_user_model()


def solicitar_senha(usuario):
    """Solicita e valida uma senha sem exibi-la no terminal."""

    while True:
        senha = getpass(f"Defina a senha para {usuario.username}: ")
        confirmacao = getpass("Confirme a senha: ")

        if senha != confirmacao:
            print("  Senhas diferentes. Tente novamente.\n")
            continue

        if len(senha) < 12:
            print("  A senha deve possuir pelo menos 12 caracteres.\n")
            continue

        try:
            validate_password(senha, user=usuario)
        except ValidationError as erro:
            print("  A senha não atende aos requisitos:")
            for mensagem in erro.messages:
                print(f"  - {mensagem}")
            print()
            continue

        return senha


def criar_usuario_padrao(username, dados, descricao):
    """Cria um usuário apenas se ele ainda não existir."""

    usuario = User.objects.filter(username=username).first()

    if usuario:
        print(f"  → {descricao} já existe. Senha preservada.")
        return usuario

    usuario = User(username=username, **dados)

    senha = solicitar_senha(usuario)

    usuario.set_password(senha)
    usuario.save()

    print(f"  ✔ {descricao} criado com sucesso!")

    return usuario


print("=" * 60)
print("  Rede Easy Saúde — Configuração Inicial do Sistema")
print("=" * 60)


# ── Usuários ──────────────────────────────────────────────────

print("\n[1/3] Criando usuários...")

gestor = criar_usuario_padrao(
    username='gestor',
    dados={
        'first_name': 'Admin',
        'last_name': 'Gestor',
        'email': 'gestor@redeeasy.com',
        'perfil': 'GESTOR',
        'is_staff': True,
        'is_superuser': True,
    },
    descricao='Gestor (Administrador)'
)

responsavel = criar_usuario_padrao(
    username='responsavel',
    dados={
        'first_name': 'Maria',
        'last_name': 'Silva',
        'email': 'responsavel@redeeasy.com',
        'perfil': 'RESPONSAVEL',
    },
    descricao='Responsável pelo Estoque'
)


# ── Produtos ──────────────────────────────────────────────────

print("\n[2/3] Criando produtos de exemplo...")

produtos_dados = [
    {'nome': 'Luva Descartável P', 'categoria': 'EPI', 'quantidade_atual': 500, 'limite_minimo': 100, 'preco_unitario': 0.45, 'descricao': 'Luva de látex descartável tamanho P'},
    {'nome': 'Luva Descartável M', 'categoria': 'EPI', 'quantidade_atual': 350, 'limite_minimo': 100, 'preco_unitario': 0.45, 'descricao': 'Luva de látex descartável tamanho M'},
    {'nome': 'Luva Descartável G', 'categoria': 'EPI', 'quantidade_atual': 80, 'limite_minimo': 100, 'preco_unitario': 0.45, 'descricao': 'Luva de látex descartável tamanho G'},
    {'nome': 'Máscara Cirúrgica', 'categoria': 'EPI', 'quantidade_atual': 1200, 'limite_minimo': 200, 'preco_unitario': 0.75, 'descricao': 'Máscara cirúrgica tripla camada'},
    {'nome': 'Álcool 70% 1L', 'categoria': 'Higiene', 'quantidade_atual': 45, 'limite_minimo': 20, 'preco_unitario': 8.90},
    {'nome': 'Álcool Gel 500ml', 'categoria': 'Higiene', 'quantidade_atual': 15, 'limite_minimo': 20, 'preco_unitario': 6.50},
    {'nome': 'Seringa 10ml', 'categoria': 'Materiais', 'quantidade_atual': 300, 'limite_minimo': 50, 'preco_unitario': 0.90},
    {'nome': 'Agulha 40x12', 'categoria': 'Materiais', 'quantidade_atual': 500, 'limite_minimo': 100, 'preco_unitario': 0.30},
    {'nome': 'Atadura 15cm', 'categoria': 'Curativo', 'quantidade_atual': 120, 'limite_minimo': 30, 'preco_unitario': 2.20},
    {'nome': 'Esparadrapo 10m', 'categoria': 'Curativo', 'quantidade_atual': 25, 'limite_minimo': 10, 'preco_unitario': 4.80},
    {'nome': 'Paracetamol 500mg', 'categoria': 'Medicamento', 'quantidade_atual': 200, 'limite_minimo': 50, 'preco_unitario': 0.60},
    {'nome': 'Dipirona 500mg', 'categoria': 'Medicamento', 'quantidade_atual': 8, 'limite_minimo': 50, 'preco_unitario': 0.55},
    {'nome': 'Termômetro Digital', 'categoria': 'Equipamento', 'quantidade_atual': 12, 'limite_minimo': 5, 'preco_unitario': 25.00},
    {'nome': 'Oxímetro', 'categoria': 'Equipamento', 'quantidade_atual': 4, 'limite_minimo': 3, 'preco_unitario': 85.00},
]

produtos_criados = []
criar_movimentacoes_exemplo = not Movimentacao.objects.exists()

for d in produtos_dados:
    quantidade_inicial = d['quantidade_atual']
    dados_produto = {**d, 'quantidade_atual': 0}
    with transaction.atomic():
        produto, criado = Produto.objects.get_or_create(
            nome=d['nome'],
            defaults=dados_produto
        )

        if criado and quantidade_inicial:
            Movimentacao(
                produto=produto,
                tipo='ENTRADA',
                quantidade=quantidade_inicial,
                usuario=gestor,
                observacao='Estoque inicial',
            ).aplicar()

    produtos_criados.append(produto)

    status = '✔' if criado else '→'
    print(f"  {status} {produto.nome} (SKU: {produto.codigo_sku})")


# ── Movimentações de exemplo ──────────────────────────────────

print("\n[3/3] Criando movimentações de exemplo...")

if criar_movimentacoes_exemplo:

    exemplos = [
        (produtos_criados[0], 'ENTRADA', 200, gestor, 'Reposição mensal de estoque'),
        (produtos_criados[3], 'ENTRADA', 500, responsavel, 'Compra emergencial'),
        (produtos_criados[0], 'SAIDA', 50, responsavel, ''),
        (produtos_criados[4], 'SAIDA', 10, responsavel, ''),
        (produtos_criados[11], 'ENTRADA', 100, gestor, 'Reposição — estoque crítico'),
        (produtos_criados[5], 'AJUSTE', 18, gestor, 'Correção de inventário físico — contagem 18'),
        (produtos_criados[6], 'SAIDA', 30, responsavel, 'Uso em procedimentos da semana'),
        (produtos_criados[1], 'ENTRADA', 150, responsavel, 'Recebimento NF 2341'),
    ]

    for produto, tipo, qtd, usuario, obs in exemplos:
        movimentacao = Movimentacao(
            produto=produto,
            tipo=tipo,
            quantidade=qtd,
            usuario=usuario,
            observacao=obs
        )

        try:
            movimentacao.aplicar()

            print(f"  ✔ {tipo} · {produto.nome} · Qtd: {qtd}")

        except ValueError as erro:
            print(f"  ✗ Pulado: {erro}")

else:
    print("  → Movimentações já existem, pulando.")


# ── Finalização ───────────────────────────────────────────────

print("\n" + "=" * 60)
print("  Configuração concluída!")
print("=" * 60)

print("\n  USUÁRIOS:")
print("  - Gestor: gestor@redeeasy.com")
print("  - Responsável: responsavel@redeeasy.com")

print("\n  As senhas foram definidas durante a criação dos usuários.")
print("  Nenhuma senha é exibida ou armazenada neste script.")

print("\n  Para iniciar o servidor:")
print("  python manage.py runserver")

print("\n  Acesse: http://127.0.0.1:8000/")
print("=" * 60)
