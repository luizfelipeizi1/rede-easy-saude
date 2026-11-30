from django.db import migrations, models
from django.db.models import Count, Q
from django.db.models.functions import Lower


def validate_existing_rows(apps, schema_editor):
    alias = schema_editor.connection.alias
    Usuario = apps.get_model('estoque', 'Usuario')
    Produto = apps.get_model('estoque', 'Produto')
    Movimentacao = apps.get_model('estoque', 'Movimentacao')

    emails_duplicados = (
        Usuario.objects.using(alias)
        .exclude(email='')
        .annotate(email_normalizado=Lower('email'))
        .values('email_normalizado')
        .annotate(total=Count('pk'))
        .filter(total__gt=1)
        .exists()
    )
    tem_saldo_negativo = Produto.objects.using(alias).filter(quantidade_atual__lt=0).exists()
    tem_limite_negativo = Produto.objects.using(alias).filter(limite_minimo__lt=0).exists()
    tem_movimentacao_invalida = Movimentacao.objects.using(alias).filter(quantidade__lte=0).exists()

    if any((emails_duplicados, tem_saldo_negativo, tem_limite_negativo, tem_movimentacao_invalida)):
        raise RuntimeError(
            'A migração de integridade encontrou registros incompatíveis (e-mail duplicado ou valores '
            'de estoque inválidos). Nenhum registro foi alterado; revise os dados antes de aplicar a migração.'
        )


class Migration(migrations.Migration):
    dependencies = [
        ('estoque', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(validate_existing_rows, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name='usuario',
            constraint=models.UniqueConstraint(
                Lower('email'),
                condition=~Q(email=''),
                name='uniq_usuario_email_ci',
            ),
        ),
        migrations.AddConstraint(
            model_name='produto',
            constraint=models.CheckConstraint(
                condition=Q(quantidade_atual__gte=0),
                name='produto_saldo_nao_negativo',
            ),
        ),
        migrations.AddConstraint(
            model_name='produto',
            constraint=models.CheckConstraint(
                condition=Q(limite_minimo__gte=0),
                name='produto_limite_nao_negativo',
            ),
        ),
        migrations.AddConstraint(
            model_name='movimentacao',
            constraint=models.CheckConstraint(
                condition=Q(quantidade__gt=0),
                name='movimentacao_quantidade_positiva',
            ),
        ),
    ]
