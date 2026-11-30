from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.db import OperationalError, transaction
from django.utils import timezone
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from datetime import datetime, date
import io

from .models import Produto, Movimentacao
from .forms import (
    LoginForm, ProdutoForm, MovimentacaoForm,
    RelatorioFiltroForm, UsuarioForm
)
from .decorators import gestor_required
from .relatorio import gerar_pdf_relatorio, gerar_csv_relatorio


# ─── UC-1: Autenticação ───────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'E-mail ou senha inválidos. Tente novamente.')
    else:
        form = LoginForm(request)
    return render(request, 'estoque/login.html', {'form': form})


@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')


# ─── Dashboard ────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    hoje = date.today()

    total_produtos     = Produto.objects.filter(ativo=True).count()
    total_movimentacoes = Movimentacao.objects.count()

    produtos_criticos  = Produto.objects.filter(ativo=True).extra(
        where=['quantidade_atual <= limite_minimo']
    ).count()

    movimentacoes_hoje = Movimentacao.objects.filter(data_hora__date=hoje).count()
    entradas_hoje      = Movimentacao.objects.filter(data_hora__date=hoje, tipo='ENTRADA').count()
    saidas_hoje        = Movimentacao.objects.filter(data_hora__date=hoje, tipo='SAIDA').count()
    ajustes_hoje       = Movimentacao.objects.filter(data_hora__date=hoje, tipo='AJUSTE').count()

    ultimas_movimentacoes = Movimentacao.objects.select_related('produto', 'usuario').all()[:10]

    produtos_alerta = Produto.objects.filter(ativo=True).extra(
        where=['quantidade_atual <= limite_minimo']
    ).order_by('quantidade_atual')[:6]

    # Tabela compacta: todos os produtos ordenados por saldo (críticos primeiro)
    produtos_estoque = Produto.objects.filter(ativo=True).order_by('quantidade_atual')[:8]

    context = {
        'total_produtos':      total_produtos,
        'total_movimentacoes': total_movimentacoes,
        'produtos_criticos':   produtos_criticos,
        'movimentacoes_hoje':  movimentacoes_hoje,
        'entradas_hoje':       entradas_hoje,
        'saidas_hoje':         saidas_hoje,
        'ajustes_hoje':        ajustes_hoje,
        'ultimas_movimentacoes': ultimas_movimentacoes,
        'produtos_alerta':     produtos_alerta,
        'produtos_estoque':    produtos_estoque,
    }
    return render(request, 'estoque/dashboard.html', context)


# ─── UC-2: Produtos (RF01) ────────────────────────────────────────────────────

@login_required
def produto_list(request):
    q = request.GET.get('q', '')
    mostrar_inativos = (
        request.GET.get('mostrar_inativos') == '1'
        and (request.user.is_gestor() or request.user.is_superuser)
    )
    produtos = Produto.objects.all() if mostrar_inativos else Produto.objects.filter(ativo=True)
    if q:
        produtos = produtos.filter(Q(nome__icontains=q) | Q(codigo_sku__icontains=q))
    produtos = produtos.order_by('nome')
    paginator = Paginator(produtos, 15)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'estoque/produto_list.html', {
        'page': page,
        'q': q,
        'mostrar_inativos': mostrar_inativos,
    })


@login_required
def produto_create(request):
    if request.method == 'POST':
        form = ProdutoForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    produto = form.save()
                    quantidade_inicial = form.cleaned_data['quantidade_inicial']
                    if quantidade_inicial:
                        Movimentacao(
                            produto=produto,
                            usuario=request.user,
                            tipo='ENTRADA',
                            quantidade=quantidade_inicial,
                            observacao='Estoque inicial',
                        ).aplicar()
                messages.success(request, f'Produto "{produto.nome}" cadastrado com sucesso!')
                return redirect('produto_list')
            except OperationalError:
                form.add_error(None, 'O banco está ocupado por outra operação. Aguarde e tente novamente.')
    else:
        form = ProdutoForm()
    return render(request, 'estoque/produto_form.html', {'form': form, 'titulo': 'Cadastrar Produto'})


@login_required
def produto_edit(request, pk):
    produto = get_object_or_404(Produto, pk=pk)
    if request.method == 'POST':
        form = ProdutoForm(request.POST, instance=produto)
        if form.is_valid():
            form.save()
            messages.success(request, f'Produto "{produto.nome}" atualizado!')
            return redirect('produto_list')
    else:
        form = ProdutoForm(instance=produto)
    return render(request, 'estoque/produto_form.html', {'form': form, 'titulo': 'Editar Produto', 'produto': produto})


@login_required
@gestor_required
@require_POST
def produto_desativar(request, pk):
    produto = get_object_or_404(Produto, pk=pk)
    produto.ativo = False
    produto.save()
    messages.warning(request, f'Produto "{produto.nome}" desativado.')
    return redirect('produto_list')


@login_required
@gestor_required
@require_POST
def produto_ativar(request, pk):
    produto = get_object_or_404(Produto, pk=pk)
    produto.ativo = True
    produto.save(update_fields=['ativo', 'atualizado_em'])
    messages.success(request, f'Produto "{produto.nome}" ativado.')
    return redirect('produto_list')


@login_required
def produto_detail(request, pk):
    produto = get_object_or_404(Produto, pk=pk)
    movimentacoes = produto.movimentacoes.select_related('usuario').all()[:20]
    return render(request, 'estoque/produto_detail.html', {
        'produto': produto,
        'movimentacoes': movimentacoes,
    })


# ─── UC-3: Movimentações (RF02, RF03, RF05, RF06) ─────────────────────────────

@login_required
def movimentacao_create(request):
    produto_id = request.GET.get('produto_id')
    initial = {}
    if produto_id:
        initial['produto'] = produto_id
    if request.method == 'POST':
        form = MovimentacaoForm(request.POST)
        if form.is_valid():
            mov = form.save(commit=False)
            mov.usuario = request.user
            try:
                mov.aplicar()   # atualiza estoque e registra o histórico atomicamente
                # RF05: alerta de estoque mínimo
                if mov.produto.estoque_critico():
                    messages.warning(
                        request,
                        f'⚠️ Atenção! O produto "{mov.produto.nome}" atingiu o limite mínimo de estoque '
                        f'({mov.produto.limite_minimo} unidades). Quantidade atual: {mov.produto.quantidade_atual}.'
                    )
                messages.success(request, f'Movimentação registrada com sucesso!')
                return redirect('movimentacao_list')
            except ValueError as e:
                messages.error(request, str(e))
            except OperationalError:
                messages.error(request, 'O estoque está sendo alterado por outra operação. Atualize e tente novamente.')
    else:
        form = MovimentacaoForm(initial=initial)
    return render(request, 'estoque/movimentacao_form.html', {'form': form})


@login_required
def movimentacao_list(request):
    movs = Movimentacao.objects.select_related('produto', 'usuario').all()
    q = request.GET.get('q', '')
    tipo = request.GET.get('tipo', '')
    if q:
        movs = movs.filter(Q(produto__nome__icontains=q) | Q(produto__codigo_sku__icontains=q))
    if tipo:
        movs = movs.filter(tipo=tipo)
    paginator = Paginator(movs, 20)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'estoque/movimentacao_list.html', {
        'page': page, 'q': q, 'tipo': tipo,
        'tipos': Movimentacao.TIPO_CHOICES,
    })


# ─── UC-4: Consultar Estoque (RF04) ───────────────────────────────────────────

@login_required
def estoque_view(request):
    q = request.GET.get('q', '')
    apenas_criticos = request.GET.get('criticos', '')
    produtos = Produto.objects.filter(ativo=True)
    if q:
        produtos = produtos.filter(Q(nome__icontains=q) | Q(codigo_sku__icontains=q))
    if apenas_criticos:
        produtos = produtos.extra(where=['quantidade_atual <= limite_minimo'])
    produtos = produtos.order_by('nome')
    paginator = Paginator(produtos, 20)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'estoque/estoque.html', {'page': page, 'q': q, 'apenas_criticos': apenas_criticos})


# ─── UC-5: Relatórios (RF07) ──────────────────────────────────────────────────

@login_required
@gestor_required
def relatorio_view(request):
    form = RelatorioFiltroForm(request.GET or None)
    movs = None
    total = 0

    if request.GET and form.is_valid():
        movs = Movimentacao.objects.select_related('produto', 'usuario').all()
        di = form.cleaned_data.get('data_inicio')
        df = form.cleaned_data.get('data_fim')
        produto = form.cleaned_data.get('produto')
        tipo = form.cleaned_data.get('tipo')
        if di:
            movs = movs.filter(data_hora__date__gte=di)
        if df:
            movs = movs.filter(data_hora__date__lte=df)
        if produto:
            movs = movs.filter(produto=produto)
        if tipo:
            movs = movs.filter(tipo=tipo)
        total = movs.count()

    return render(request, 'estoque/relatorio.html', {
        'form': form,
        'movs': movs,
        'total': total,
    })


@login_required
@gestor_required
def relatorio_exportar(request, formato):
    form = RelatorioFiltroForm(request.GET)
    if not form.is_valid():
        messages.error(request, 'Filtros inválidos.')
        return redirect('relatorio')

    movs = Movimentacao.objects.select_related('produto', 'usuario').all()
    di = form.cleaned_data.get('data_inicio')
    df = form.cleaned_data.get('data_fim')
    produto = form.cleaned_data.get('produto')
    tipo = form.cleaned_data.get('tipo')
    if di:
        movs = movs.filter(data_hora__date__gte=di)
    if df:
        movs = movs.filter(data_hora__date__lte=df)
    if produto:
        movs = movs.filter(produto=produto)
    if tipo:
        movs = movs.filter(tipo=tipo)

    if not movs.exists():
        messages.warning(request, 'Nenhuma movimentação encontrada no período selecionado.')
        return redirect('relatorio')

    if formato == 'pdf':
        buffer = gerar_pdf_relatorio(movs, di, df)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="relatorio_movimentacoes.pdf"'
        return response
    elif formato == 'csv':
        content = gerar_csv_relatorio(movs)
        response = HttpResponse(content, content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = f'attachment; filename="relatorio_movimentacoes.csv"'
        return response
    else:
        messages.error(request, 'Formato de exportação inválido.')
        return redirect('relatorio')


# ─── RF08: Gestão de Usuários ─────────────────────────────────────────────────

from django.contrib.auth import get_user_model
User = get_user_model()


@login_required
@gestor_required
def usuario_list(request):
    usuarios = User.objects.all().order_by('first_name', 'last_name')
    return render(request, 'estoque/usuario_list.html', {'usuarios': usuarios})


@login_required
@gestor_required
def usuario_create(request):
    if request.method == 'POST':
        form = UsuarioForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            password = form.cleaned_data.get('password')
            if password:
                user.set_password(password)
            else:
                messages.error(request, 'A senha é obrigatória para novos usuários.')
                return render(request, 'estoque/usuario_form.html', {'form': form, 'titulo': 'Novo Usuário'})
            user.save()
            messages.success(request, f'Usuário "{user.get_full_name()}" criado com sucesso!')
            return redirect('usuario_list')
    else:
        form = UsuarioForm()
    return render(request, 'estoque/usuario_form.html', {'form': form, 'titulo': 'Novo Usuário'})


@login_required
@gestor_required
def usuario_edit(request, pk):
    usuario = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UsuarioForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            messages.success(request, f'Usuário "{usuario.get_full_name()}" atualizado!')
            return redirect('usuario_list')
    else:
        form = UsuarioForm(instance=usuario)
    return render(request, 'estoque/usuario_form.html', {
        'form': form, 'titulo': 'Editar Usuário', 'usuario': usuario
    })


@login_required
@gestor_required
@require_POST
def usuario_toggle(request, pk):
    usuario = get_object_or_404(User, pk=pk)
    if usuario == request.user:
        messages.error(request, 'Você não pode desativar sua própria conta.')
        return redirect('usuario_list')
    usuario.is_active = not usuario.is_active
    usuario.save()
    status = 'ativado' if usuario.is_active else 'desativado'
    messages.success(request, f'Usuário "{usuario.get_full_name()}" {status}.')
    return redirect('usuario_list')


# ─── API auxiliar ─────────────────────────────────────────────────────────────

@login_required
def api_produto_saldo(request, pk):
    produto = get_object_or_404(Produto, pk=pk)
    return JsonResponse({
        'id': produto.pk,
        'nome': produto.nome,
        'quantidade_atual': produto.quantidade_atual,
        'limite_minimo': produto.limite_minimo,
        'critico': produto.estoque_critico(),
    })


# ─── Páginas de erro personalizadas ──────────────────────────────────────────

def erro_404(request, exception=None):
    return render(request, '404.html', status=404)


def erro_500(request):
    return render(request, '500.html', status=500)
