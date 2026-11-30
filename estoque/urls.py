from django.urls import path
from . import views

urlpatterns = [
    # UC-1: Autenticação
    path('', views.login_view, name='login_root'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # UC-2: Produtos (RF01)
    path('produtos/', views.produto_list, name='produto_list'),
    path('produtos/novo/', views.produto_create, name='produto_create'),
    path('produtos/<int:pk>/editar/', views.produto_edit, name='produto_edit'),
    path('produtos/<int:pk>/desativar/', views.produto_desativar, name='produto_desativar'),
    path('produtos/<int:pk>/ativar/', views.produto_ativar, name='produto_ativar'),
    path('produtos/<int:pk>/', views.produto_detail, name='produto_detail'),

    # UC-3: Movimentações (RF02, RF03, RF05, RF06)
    path('movimentacoes/', views.movimentacao_list, name='movimentacao_list'),
    path('movimentacoes/nova/', views.movimentacao_create, name='movimentacao_create'),

    # UC-4: Estoque (RF04)
    path('estoque/', views.estoque_view, name='estoque'),

    # UC-5: Relatórios (RF07)
    path('relatorios/', views.relatorio_view, name='relatorio'),
    path('relatorios/exportar/<str:formato>/', views.relatorio_exportar, name='relatorio_exportar'),

    # RF08: Usuários
    path('usuarios/', views.usuario_list, name='usuario_list'),
    path('usuarios/novo/', views.usuario_create, name='usuario_create'),
    path('usuarios/<int:pk>/editar/', views.usuario_edit, name='usuario_edit'),
    path('usuarios/<int:pk>/toggle/', views.usuario_toggle, name='usuario_toggle'),

    # API
    path('api/produto/<int:pk>/saldo/', views.api_produto_saldo, name='api_produto_saldo'),
]
