from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Produto, Movimentacao


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'perfil', 'is_active']
    list_filter = ['perfil', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Dados Adicionais', {'fields': ('cpf', 'perfil')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Dados Adicionais', {'fields': ('email', 'first_name', 'last_name', 'cpf', 'perfil')}),
    )


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'codigo_sku', 'categoria', 'quantidade_atual', 'limite_minimo', 'ativo']
    list_filter = ['categoria', 'ativo']
    search_fields = ['nome', 'codigo_sku']
    readonly_fields = ['quantidade_atual']


@admin.register(Movimentacao)
class MovimentacaoAdmin(admin.ModelAdmin):
    list_display = ['produto', 'tipo', 'quantidade', 'usuario', 'data_hora']
    list_filter = ['tipo', 'data_hora']
    search_fields = ['produto__nome', 'usuario__username']
    readonly_fields = ['data_hora']

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
