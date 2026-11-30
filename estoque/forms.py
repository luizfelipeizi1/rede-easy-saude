from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import get_user_model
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
    class Meta:
        model = Produto
        fields = ['nome', 'categoria', 'codigo_sku', 'descricao', 'quantidade_atual', 'preco_unitario', 'limite_minimo']
        labels = {
            'nome': 'Nome do Produto *',
            'categoria': 'Categoria *',
            'codigo_sku': 'Código SKU',
            'descricao': 'Descrição',
            'quantidade_atual': 'Quantidade Inicial *',
            'preco_unitario': 'Preço Unitário (R$)',
            'limite_minimo': 'Limite Mínimo de Estoque',
        }
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Luva Descartável M'}),
            'categoria': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: EPI, Medicamento'}),
            'codigo_sku': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Gerado automaticamente se vazio'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descrição opcional do produto'}),
            'quantidade_atual': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'preco_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'limite_minimo': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def clean_nome(self):
        nome = self.cleaned_data.get('nome', '').strip()
        if not nome:
            raise forms.ValidationError('O nome do produto é obrigatório.')
        return nome

    def clean_quantidade_atual(self):
        qtd = self.cleaned_data.get('quantidade_atual')
        if qtd is None or qtd < 0:
            raise forms.ValidationError('A quantidade inicial não pode ser negativa.')
        return qtd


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

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user
