from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Q
from django.db.models.functions import Lower
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class ProdutoQuerySet(models.QuerySet):
    def update(self, **kwargs):
        if 'quantidade_atual' in kwargs:
            raise ValidationError('Altere o estoque registrando uma movimentação.')
        return super().update(**kwargs)

    def bulk_update(self, objs, fields, batch_size=None):
        if 'quantidade_atual' in fields:
            raise ValidationError('Altere o estoque registrando uma movimentação.')
        return super().bulk_update(objs, fields, batch_size=batch_size)

    def bulk_create(self, objs, *args, **kwargs):
        objs = list(objs)
        if any(produto.quantidade_atual != 0 for produto in objs):
            raise ValidationError('O estoque inicial deve ser registrado como movimentação.')
        return super().bulk_create(objs, *args, **kwargs)


class MovimentacaoQuerySet(models.QuerySet):
    def update(self, **kwargs):
        raise ValidationError('O histórico de movimentações não pode ser alterado diretamente.')

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError('O histórico de movimentações não pode ser alterado diretamente.')

    def bulk_create(self, objs, *args, **kwargs):
        raise ValidationError('Registre movimentações pelo método aplicar().')

    def delete(self):
        raise ValidationError('O histórico de movimentações não pode ser excluído diretamente.')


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
        constraints = [
            models.UniqueConstraint(
                Lower('email'),
                condition=~Q(email=''),
                name='uniq_usuario_email_ci',
            ),
        ]

    def clean(self):
        super().clean()
        if self.email:
            duplicados = type(self).objects.filter(email__iexact=self.email)
            if self.pk:
                duplicados = duplicados.exclude(pk=self.pk)
            if duplicados.exists():
                raise ValidationError({'email': 'Já existe um usuário com este e-mail.'})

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
    objects = ProdutoQuerySet.as_manager()

    class Meta:
        verbose_name = 'Produto'
        verbose_name_plural = 'Produtos'
        ordering = ['nome']
        constraints = [
            models.CheckConstraint(
                condition=Q(quantidade_atual__gte=0),
                name='produto_saldo_nao_negativo',
            ),
            models.CheckConstraint(
                condition=Q(limite_minimo__gte=0),
                name='produto_limite_nao_negativo',
            ),
        ]

    def __str__(self):
        return f'{self.nome} (SKU: {self.codigo_sku or "N/A"})'

    def estoque_critico(self):
        """RF05: verifica se quantidade está igual ou abaixo do limite mínimo."""
        return self.quantidade_atual <= self.limite_minimo

    def save(self, *args, **kwargs):
        autorizado_por_movimentacao = getattr(self, '_atualizacao_por_movimentacao', False)
        if self._state.adding:
            if self.quantidade_atual != 0 and not autorizado_por_movimentacao:
                raise ValidationError({
                    'quantidade_atual': 'O estoque inicial deve ser registrado como movimentação.'
                })
        elif not autorizado_por_movimentacao:
            atual = type(self).objects.filter(pk=self.pk).values_list('quantidade_atual', flat=True).first()
            altera_saldo = kwargs.get('update_fields') is None or 'quantidade_atual' in kwargs['update_fields']
            if atual is not None and atual != self.quantidade_atual and altera_saldo:
                raise ValidationError({
                    'quantidade_atual': 'Altere o estoque registrando uma movimentação.'
                })
        if self.quantidade_atual < 0:
            raise ValidationError({'quantidade_atual': 'O estoque não pode ser negativo.'})
        if self.limite_minimo < 0:
            raise ValidationError({'limite_minimo': 'O limite mínimo não pode ser negativo.'})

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
    objects = MovimentacaoQuerySet.as_manager()

    class Meta:
        verbose_name = 'Movimentação'
        verbose_name_plural = 'Movimentações'
        ordering = ['-data_hora']
        constraints = [
            models.CheckConstraint(
                condition=Q(quantidade__gt=0),
                name='movimentacao_quantidade_positiva',
            ),
        ]

    def clean(self):
        super().clean()
        erros = {}
        if self.quantidade is not None and self.quantidade <= 0:
            erros['quantidade'] = 'A quantidade deve ser maior que zero.'
        if self.tipo == 'AJUSTE' and not (self.observacao or '').strip():
            erros['observacao'] = 'A observação é obrigatória para ajustes de estoque.'
        if erros:
            raise ValidationError(erros)

    def __str__(self):
        return f'{self.get_tipo_display()} | {self.produto.nome} | Qtd: {self.quantidade} | {self.data_hora:%d/%m/%Y %H:%M}'

    def aplicar(self):
        """
        Atualiza saldo e registra a movimentação na mesma transação.
        RN-1 (UC-3): bloqueia saída que excede estoque.
        """
        if self.pk:
            raise ValidationError('Esta movimentação já foi registrada.')

        self.full_clean()
        with transaction.atomic():
            produto = Produto.objects.select_for_update().get(pk=self.produto_id)
            if self.tipo == 'ENTRADA':
                novo_saldo = produto.quantidade_atual + self.quantidade
            elif self.tipo == 'SAIDA':
                if self.quantidade > produto.quantidade_atual:
                    raise ValueError(
                        f'Estoque insuficiente. Disponível: {produto.quantidade_atual}, '
                        f'solicitado: {self.quantidade}.'
                    )
                novo_saldo = produto.quantidade_atual - self.quantidade
            elif self.tipo == 'AJUSTE':
                novo_saldo = self.quantidade
            else:
                raise ValidationError({'tipo': 'Tipo de movimentação inválido.'})

            produto.quantidade_atual = novo_saldo
            produto._atualizacao_por_movimentacao = True
            try:
                produto.save(update_fields=['quantidade_atual', 'atualizado_em'])
            finally:
                del produto._atualizacao_por_movimentacao
            self.produto = produto
            self._registro_com_saldo = True
            try:
                self.save(force_insert=True)
            finally:
                del self._registro_com_saldo

        return self

    def save(self, *args, **kwargs):
        if not getattr(self, '_registro_com_saldo', False):
            raise ValidationError(
                'Registre movimentações pelo método aplicar() para manter o saldo e o histórico sincronizados.'
            )
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError('O histórico de movimentações não pode ser excluído diretamente.')
