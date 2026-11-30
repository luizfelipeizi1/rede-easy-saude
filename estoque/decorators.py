from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def gestor_required(view_func):
    """Restringe a view apenas a usuários com perfil GESTOR (RNF06)."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_gestor() and not request.user.is_superuser:
            messages.error(request, 'Acesso restrito a Gestores.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped
