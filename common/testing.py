from django.core.cache import cache
from rest_framework.test import APITestCase

from contas.models import Perfil, Usuario

SENHA = "Senha@Forte2026"


class BaseAPITestCase(APITestCase):
    def setUp(self):
        cache.clear()  # zera o contador de throttling entre os testes

    def criar_usuario(self, email="user@email.com", admin=False, nome="Usuário Teste"):
        perfil, _ = Perfil.objects.get_or_create(nome=Perfil.ADMIN if admin else Perfil.USUARIO)
        return Usuario.objects.create_user(
            email=email, password=SENHA, nome=nome, telefone="61999998888",
            perfil=perfil, is_staff=admin,
        )

    def logar(self, usuario):
        self.client.force_authenticate(user=usuario)
