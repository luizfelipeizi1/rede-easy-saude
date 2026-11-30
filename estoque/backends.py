from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailBackend(ModelBackend):
    """
    Permite autenticação por e-mail além do username padrão do Django.
    UC-1: usuário informa e-mail e senha.
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        if not username or password is None:
            return None

        usuarios = list(UserModel.objects.filter(email__iexact=username)[:2])
        if len(usuarios) != 1:
            return None

        user = usuarios[0]
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
