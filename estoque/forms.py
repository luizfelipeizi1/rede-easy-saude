from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import Produto, Movimentacao

User = get_user_model()


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'seu@email.com',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••',
        })
    )


class ProdutoForm(forms.ModelForm):
    quantidade_inicial = forms.IntegerField(
        label='Quantidade Inicial',
        min_value=0,
        initial=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
    )

    class Meta:
        model = Produto
        fields = ['nome', 'categoria', 'codigo_sku', 'descricao', 'preco_unitario', 'limite_minimo']
        labels = {
            'nome': 'Nome do Produto *',
            'categoria': 'Categoria *',
            'codigo_sku': 'Código SKU',
            'descricao': 'Descrição',
            'preco_unitario': 'Preço Unitário (R$)',
            'limite_minimo': 'Limite Mínimo de Estoque',
        }
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Luva Descartável M'}),
            'categoria': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: EPI, Medicamento'}),
            'codigo_sku': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Gerado automaticamente se vazio'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descrição opcional do produto'}),
            'preco_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'limite_minimo': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['quantidade_inicial'].required = False
            self.fields['quantidade_inicial'].disabled = True
            self.fields['quantidade_inicial'].initial = self.instance.quantidade_atual

    def clean_nome(self):
        nome = self.cleaned_data.get('nome', '').strip()
        if not nome:
            raise forms.ValidationError('O nome do produto é obrigatório.')
        return nome

    def clean_quantidade_inicial(self):
        qtd = self.cleaned_data.get('quantidade_inicial')
        if qtd is None or qtd < 0:
            raise forms.ValidationError('A quantidade inicial não pode ser negativa.')
        return qtd

    def save(self, commit=True):
        produto = super().save(commit=False)
        if commit:
            if produto.pk:
                produto.save(update_fields=[*self.Meta.fields, 'atualizado_em'])
            else:
                produto.save()
            self.save_m2m()
        return produto


class MovimentacaoForm(forms.ModelForm):
    class Meta:
        model = Movimentacao
        fields = ['produto', 'tipo', 'quantidade', 'observacao']
        labels = {
            'produto': 'Produto *',
            'tipo': 'Tipo de Movimentação *',
            'quantidade': 'Quantidade *',
            'observacao': 'Observação',
        }
        widgets = {
            'produto': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'quantidade': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'observacao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Informe o motivo (obrigatório para Ajuste)',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['produto'].queryset = Produto.objects.filter(ativo=True).order_by('nome')

    def clean(self):
        cleaned = super().clean()
        tipo = cleaned.get('tipo')
        obs = cleaned.get('observacao', '').strip()
        qtd = cleaned.get('quantidade')
        if tipo == 'AJUSTE' and not obs:
            raise forms.ValidationError('O campo Observação é obrigatório para movimentações do tipo Ajuste.')
        if qtd is not None and qtd <= 0:
            raise forms.ValidationError('A quantidade deve ser maior que zero.')
        return cleaned


class RelatorioFiltroForm(forms.Form):
    data_inicio = forms.DateField(
        label='Data Inicial',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        required=False,
    )
    data_fim = forms.DateField(
        label='Data Final',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        required=False,
    )
    produto = forms.ModelChoiceField(
        queryset=Produto.objects.filter(ativo=True).order_by('nome'),
        label='Produto (opcional)',
        required=False,
        empty_label='Todos os produtos',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    tipo = forms.ChoiceField(
        choices=[('', 'Todos os tipos')] + Movimentacao.TIPO_CHOICES,
        label='Tipo (opcional)',
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )


class UsuarioForm(forms.ModelForm):
    password = forms.CharField(
        label='Senha',
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Deixe em branco para não alterar'}),
        help_text='Preencha apenas para definir/alterar a senha.'
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username', 'cpf', 'perfil', 'is_active']
        labels = {
            'first_name': 'Nome *',
            'last_name': 'Sobrenome *',
            'email': 'E-mail *',
            'username': 'Login (usuário) *',
            'cpf': 'CPF',
            'perfil': 'Perfil *',
            'is_active': 'Usuário ativo',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'cpf': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '000.000.000-00'}),
            'perfil': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        self.fields['password'].required = self.instance._state.adding

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if not email:
            raise forms.ValidationError('O e-mail é obrigatório.')
        duplicados = User.objects.filter(email__iexact=email)
        if self.instance.pk:
            duplicados = duplicados.exclude(pk=self.instance.pk)
        if duplicados.exists():
            raise forms.ValidationError('Já existe um usuário com este e-mail.')
        return email

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('password')
        if password:
            for field in ('username', 'email', 'first_name', 'last_name'):
                if field in cleaned:
                    setattr(self.instance, field, cleaned[field])
            try:
                validate_password(password, user=self.instance)
            except ValidationError as error:
                self.add_error('password', error)
        elif self.instance._state.adding:
            self.add_error('password', 'A senha é obrigatória para novos usuários.')
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user
