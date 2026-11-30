from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class Usuario(AbstractUser):
    """
    Modelo de usuário customizado com perfil de Gestor ou Responsável pelo Estoque.
    RNF06: senhas criptografadas pelo Django; acesso restrito por perfil.
    """
    PERFIL_CHOICES = [
        ('GESTOR', 'Gestor'),
        ('RESPONSAVEL', 'Responsável pelo Estoque'),
    ]
    cpf = models.CharField('CPF', max_length=14, blank=True)
    perfil = models.CharField('Perfil', max_length=20, choices=PERFIL_CHOICES, default='RESPONSAVEL')

    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_perfil_display()})'

    def is_gestor(self):
        return self.perfil == 'GESTOR'


class Produto(models.Model):
    """
    RF01: cadastro, edição e listagem de produtos.
    RF05: alerta de estoque mínimo.
    """
    codigo_sku = models.CharField('Código SKU', max_length=50, unique=True, blank=True, null=True)
    nome = models.CharField('Nome', max_length=200)
    categoria = models.CharField('Categoria', max_length=100)
    descricao = models.TextField('Descrição', blank=True)
    quantidade_atual = models.IntegerField('Quantidade Atual', default=0)
    preco_unitario = models.DecimalField('Preço Unitário', max_digits=10, decimal_places=2, null=True, blank=True)
    limite_minimo = models.IntegerField('Limite Mínimo', default=0)
    ativo = models.BooleanField('Ativo', default=True)
    criado_em = models.DateTimeField('Criado em', auto_now_add=True)
    atualizado_em = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        verbose_name = 'Produto'
        verbose_name_plural = 'Produtos'
        ordering = ['nome']

    def __str__(self):
        return f'{self.nome} (SKU: {self.codigo_sku or "N/A"})'

    def estoque_critico(self):
        """RF05: verifica se quantidade está igual ou abaixo do limite mínimo."""
        return self.quantidade_atual <= self.limite_minimo

    def save(self, *args, **kwargs):
        # Gera SKU automático se não informado
        if not self.codigo_sku:
            super().save(*args, **kwargs)
            self.codigo_sku = f'MED-{self.pk:05d}'
            kwargs['force_insert'] = False
        super().save(*args, **kwargs)


class Movimentacao(models.Model):
    """
    RF02: registro de entradas e saídas.
    RF03: atualização em tempo real.
    RF06: ajuste de estoque com observação.
    UC-3: registra usuário, data/hora, tipo, quantidade e observação.
    """
    TIPO_CHOICES = [
        ('ENTRADA', 'Entrada'),
        ('SAIDA', 'Saída'),
        ('AJUSTE', 'Ajuste'),
    ]
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name='movimentacoes', verbose_name='Produto')
    usuario = models.ForeignKey(
        'estoque.Usuario', on_delete=models.PROTECT, related_name='movimentacoes', verbose_name='Usuário'
    )
    tipo = models.CharField('Tipo', max_length=10, choices=TIPO_CHOICES)
    quantidade = models.IntegerField('Quantidade')
    observacao = models.TextField('Observação', blank=True)
    data_hora = models.DateTimeField('Data/Hora', default=timezone.now)

    class Meta:
        verbose_name = 'Movimentação'
        verbose_name_plural = 'Movimentações'
        ordering = ['-data_hora']

    def __str__(self):
        return f'{self.get_tipo_display()} | {self.produto.nome} | Qtd: {self.quantidade} | {self.data_hora:%d/%m/%Y %H:%M}'

    def aplicar(self):
        """
        RF03: atualiza quantidade_atual do produto.
        RN-1 (UC-3): bloqueia saída que excede estoque.
        """
        produto = self.produto
        if self.tipo == 'ENTRADA':
            produto.quantidade_atual += self.quantidade
        elif self.tipo == 'SAIDA':
            if self.quantidade > produto.quantidade_atual:
                raise ValueError(
                    f'Estoque insuficiente. Disponível: {produto.quantidade_atual}, solicitado: {self.quantidade}.'
                )
            produto.quantidade_atual -= self.quantidade
        elif self.tipo == 'AJUSTE':
            # Ajuste define o valor absoluto
            produto.quantidade_atual = self.quantidade
        produto.save()
