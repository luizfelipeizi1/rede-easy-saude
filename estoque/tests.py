from unittest.mock import patch

from django.contrib.auth import authenticate, get_user_model
from django.core.exceptions import ValidationError
from django.db import DatabaseError, IntegrityError, OperationalError, connection, transaction
from django.test import Client, TestCase
from django.urls import reverse

from .backends import EmailBackend
from .forms import ProdutoForm, UsuarioForm
from .models import Movimentacao, Produto


User = get_user_model()


class UserFormTests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            username='manager',
            email='manager@example.test',
            password='Existing-Password-123!z',
            perfil='GESTOR',
            is_staff=True,
            is_superuser=True,
        )

    def form_data(self, **overrides):
        data = {
            'first_name': 'Alex',
            'last_name': 'Example',
            'email': 'alex@example.test',
            'username': 'alex-example',
            'cpf': '',
            'perfil': 'RESPONSAVEL',
            'is_active': 'on',
            'password': 'Zebra-River-!39-Cloud',
        }
        data.update(overrides)
        return data

    def test_user_creation_validates_password_and_hashes_it(self):
        form = UsuarioForm(self.form_data())
        self.assertTrue(form.is_valid(), form.errors)

        user = form.save()

        self.assertNotEqual(user.password, 'Zebra-River-!39-Cloud')
        self.assertTrue(user.check_password('Zebra-River-!39-Cloud'))
        self.assertEqual(user.email, 'alex@example.test')

    def test_user_creation_rejects_weak_password(self):
        form = UsuarioForm(self.form_data(password='123'))

        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)

    def test_user_edit_validates_new_password_and_preserves_blank_password(self):
        user = User.objects.create_user(
            username='edit-target',
            email='target@example.test',
            password='Original-Password-44!x',
            perfil='RESPONSAVEL',
        )
        data = self.form_data(
            first_name=user.first_name or 'Target',
            last_name=user.last_name or 'User',
            email=user.email,
            username=user.username,
            perfil=user.perfil,
            password='',
        )
        form = UsuarioForm(data, instance=user)
        self.assertTrue(form.is_valid(), form.errors)
        saved = form.save()
        self.assertTrue(saved.check_password('Original-Password-44!x'))

        data['password'] = '123'
        weak_form = UsuarioForm(data, instance=user)
        self.assertFalse(weak_form.is_valid())
        self.assertIn('password', weak_form.errors)

    def test_duplicate_email_is_rejected_case_insensitively(self):
        User.objects.create_user(
            username='another-user',
            email='taken@example.test',
            password='Unrelated-Password-45!q',
            perfil='RESPONSAVEL',
        )
        form = UsuarioForm(self.form_data(email='TAKEN@example.test'))

        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)


class EmailAuthenticationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='email-login',
            email='person@example.test',
            password='Correct-Password-57!x',
            perfil='RESPONSAVEL',
        )

    def test_authentication_uses_case_insensitive_email(self):
        user = authenticate(username='PERSON@example.test', password='Correct-Password-57!x')
        self.assertEqual(user, self.user)

    def test_login_view_accepts_email_and_rejects_bad_password(self):
        client = Client()
        response = client.post(reverse('login'), {
            'username': 'person@example.test',
            'password': 'Correct-Password-57!x',
        })
        self.assertRedirects(response, reverse('dashboard'))

        client.logout()
        response = client.post(reverse('login'), {
            'username': 'person@example.test',
            'password': 'not-the-password',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_backend_fails_closed_if_duplicate_emails_are_returned(self):
        duplicate = User(
            username='duplicate',
            email='person@example.test',
            password=self.user.password,
        )
        with patch.object(User.objects, 'filter', return_value=[self.user, duplicate]):
            result = EmailBackend().authenticate(
                request=None,
                username='person@example.test',
                password='Correct-Password-57!x',
            )

        self.assertIsNone(result)


class HttpMethodAndPermissionTests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            username='manager-http',
            email='manager-http@example.test',
            password='Manager-Password-68!m',
            perfil='GESTOR',
            is_staff=True,
            is_superuser=True,
        )
        self.staff = User.objects.create_user(
            username='staff-http',
            email='staff-http@example.test',
            password='Staff-Password-69!s',
            perfil='RESPONSAVEL',
        )
        self.product = Produto.objects.create(nome='Produto HTTP', categoria='Teste')
        self.inactive_product = Produto.objects.create(nome='Produto inativo', categoria='Teste', ativo=False)
        self.client.force_login(self.manager)

    def test_get_requests_do_not_change_logout_or_product_or_user_state(self):
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 405)

        response = self.client.get(reverse('produto_desativar', args=[self.product.pk]))
        self.assertEqual(response.status_code, 405)
        response = self.client.get(reverse('produto_ativar', args=[self.inactive_product.pk]))
        self.assertEqual(response.status_code, 405)
        response = self.client.get(reverse('usuario_toggle', args=[self.staff.pk]))
        self.assertEqual(response.status_code, 405)

        self.product.refresh_from_db()
        self.inactive_product.refresh_from_db()
        self.staff.refresh_from_db()
        self.assertTrue(self.product.ativo)
        self.assertFalse(self.inactive_product.ativo)
        self.assertTrue(self.staff.is_active)
        self.assertTrue(self.client.session.get('_auth_user_id'))

    def test_management_and_edit_templates_render_post_actions_and_read_only_stock(self):
        response = self.client.get(reverse('produto_list'), {'mostrar_inativos': '1'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'csrfmiddlewaretoken')

        response = self.client.get(reverse('produto_edit', args=[self.product.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Estoque Atual')
        self.assertNotContains(response, 'name="quantidade_atual"')

        response = self.client.get(reverse('usuario_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'csrfmiddlewaretoken')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'action="/logout/"')

    def test_admin_state_changes_require_post_and_work(self):
        response = self.client.post(reverse('produto_desativar', args=[self.product.pk]))
        self.assertRedirects(response, reverse('produto_list'))
        self.product.refresh_from_db()
        self.assertFalse(self.product.ativo)

        response = self.client.post(reverse('produto_ativar', args=[self.inactive_product.pk]))
        self.assertRedirects(response, reverse('produto_list'))
        self.inactive_product.refresh_from_db()
        self.assertTrue(self.inactive_product.ativo)

        response = self.client.post(reverse('usuario_toggle', args=[self.staff.pk]))
        self.assertRedirects(response, reverse('usuario_list'))
        self.staff.refresh_from_db()
        self.assertFalse(self.staff.is_active)

    def test_non_manager_cannot_change_product_or_user_status(self):
        self.client.force_login(self.staff)
        response = self.client.post(reverse('produto_desativar', args=[self.product.pk]))
        self.assertRedirects(response, reverse('dashboard'))
        response = self.client.post(reverse('usuario_toggle', args=[self.manager.pk]))
        self.assertRedirects(response, reverse('dashboard'))

        self.product.refresh_from_db()
        self.manager.refresh_from_db()
        self.assertTrue(self.product.ativo)
        self.assertTrue(self.manager.is_active)

    def test_csrf_is_required_for_state_changes(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.manager)
        response = client.post(reverse('produto_desativar', args=[self.product.pk]))
        self.assertEqual(response.status_code, 403)
        self.product.refresh_from_db()
        self.assertTrue(self.product.ativo)

    def test_post_logout_ends_session(self):
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'))
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, reverse('login') + '?next=' + reverse('dashboard'))


class StockIntegrityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='stock-user',
            email='stock-user@example.test',
            password='Stock-Password-70!s',
            perfil='RESPONSAVEL',
        )
        self.product = Produto.objects.create(nome='Produto estoque', categoria='Teste')

    def apply(self, tipo, quantidade, observacao=''):
        return Movimentacao(
            produto=self.product,
            usuario=self.user,
            tipo=tipo,
            quantidade=quantidade,
            observacao=observacao,
        ).aplicar()

    def test_entries_exits_and_adjustments_keep_auditable_history(self):
        self.apply('ENTRADA', 10)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantidade_atual, 10)

        self.apply('SAIDA', 3)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantidade_atual, 7)

        self.apply('AJUSTE', 4, 'Contagem física')
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantidade_atual, 4)
        self.assertEqual(Movimentacao.objects.count(), 3)

    def test_insufficient_stock_does_not_change_balance_or_create_history(self):
        self.apply('ENTRADA', 2)
        with self.assertRaisesRegex(ValueError, 'Estoque insuficiente'):
            self.apply('SAIDA', 3)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantidade_atual, 2)
        self.assertEqual(Movimentacao.objects.count(), 1)

    def test_adjustment_requires_an_observation_and_positive_quantity(self):
        with self.assertRaises(ValidationError):
            self.apply('AJUSTE', 5)
        with self.assertRaises(ValidationError):
            self.apply('ENTRADA', 0)
        self.assertEqual(Movimentacao.objects.count(), 0)

    def test_movement_save_failure_rolls_back_stock_update(self):
        movement = Movimentacao(
            produto=self.product,
            usuario=self.user,
            tipo='ENTRADA',
            quantidade=9,
        )
        with patch.object(Movimentacao, 'save', side_effect=DatabaseError('simulated save failure')):
            with self.assertRaises(DatabaseError):
                movement.aplicar()

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantidade_atual, 0)
        self.assertEqual(Movimentacao.objects.count(), 0)

    def test_direct_product_stock_change_is_rejected(self):
        self.product.quantidade_atual = 5
        with self.assertRaises(ValidationError):
            self.product.save()
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantidade_atual, 0)

    def test_queryset_operations_cannot_bypass_stock_history(self):
        with self.assertRaises(ValidationError):
            Produto.objects.filter(pk=self.product.pk).update(quantidade_atual=4)
        with self.assertRaises(ValidationError):
            Produto.objects.bulk_update([self.product], ['quantidade_atual'])
        with self.assertRaises(ValidationError):
            Produto.objects.bulk_create([
                Produto(nome='Sem histórico', categoria='Teste', quantidade_atual=4)
            ])

        movement = self.apply('ENTRADA', 4)
        movement.observacao = 'tentativa de alterar histórico'
        with self.assertRaises(ValidationError):
            movement.save()
        with self.assertRaises(ValidationError):
            Movimentacao.objects.filter(pk=movement.pk).update(quantidade=5)
        with self.assertRaises(ValidationError):
            Movimentacao.objects.bulk_create([
                Movimentacao(
                    produto=self.product,
                    usuario=self.user,
                    tipo='ENTRADA',
                    quantidade=1,
                )
            ])

    def test_product_database_constraint_rejects_negative_stock(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    table = connection.ops.quote_name(Produto._meta.db_table)
                    cursor.execute(
                        f'UPDATE {table} SET quantidade_atual = -1 WHERE id = %s',
                        [self.product.pk],
                    )

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantidade_atual, 0)

    def test_product_edit_form_ignores_tampered_stock_value(self):
        self.apply('ENTRADA', 6)
        form = ProdutoForm({
            'nome': self.product.nome,
            'categoria': self.product.categoria,
            'codigo_sku': self.product.codigo_sku,
            'descricao': self.product.descricao,
            'quantidade_inicial': '500',
            'preco_unitario': '',
            'limite_minimo': '0',
        }, instance=self.product)
        self.assertNotIn('quantidade_atual', form.fields)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantidade_atual, 6)

    def test_product_creation_records_initial_quantity_as_entry(self):
        client = Client()
        client.force_login(self.user)
        response = client.post(reverse('produto_create'), {
            'nome': 'Produto inicial',
            'categoria': 'Teste',
            'codigo_sku': '',
            'descricao': '',
            'quantidade_inicial': '12',
            'preco_unitario': '',
            'limite_minimo': '2',
        })
        self.assertRedirects(response, reverse('produto_list'))
        product = Produto.objects.get(nome='Produto inicial')
        self.assertEqual(product.quantidade_atual, 12)
        movement = Movimentacao.objects.get(produto=product)
        self.assertEqual(movement.tipo, 'ENTRADA')
        self.assertEqual(movement.quantidade, 12)
        self.assertEqual(movement.usuario, self.user)

    def test_database_lock_error_is_reported_without_partial_stock_change(self):
        client = Client()
        client.force_login(self.user)
        with patch.object(Movimentacao, 'aplicar', side_effect=OperationalError('database is locked')):
            response = client.post(reverse('movimentacao_create'), {
                'produto': self.product.pk,
                'tipo': 'ENTRADA',
                'quantidade': '3',
                'observacao': '',
            })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Atualize e tente novamente')
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantidade_atual, 0)
        self.assertEqual(Movimentacao.objects.count(), 0)
