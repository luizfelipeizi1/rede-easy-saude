from .models import Produto


def estoque_critico(request):
    """
    Injeta a contagem de produtos críticos em todos os templates.
    Exibe alerta na topbar e badge na sidebar (RF05).
    """
    if not request.user.is_authenticated:
        return {}
    count = Produto.objects.filter(ativo=True).extra(
        where=['quantidade_atual <= limite_minimo']
    ).count()
    return {'produtos_criticos_count': count}
