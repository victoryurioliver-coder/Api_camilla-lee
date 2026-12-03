import re

from django.core import mail

from common.testing import SENHA, BaseAPITestCase
from contas.models import HistoricoLogin, Usuario

CADASTRO = {"nome": "Maria Silva", "email": "maria@email.com", "telefone": "61999998888", "senha": SENHA}


class AuthTests(BaseAPITestCase):
    def test_cadastro_ok_e_perfil_usuario(self):
        r = self.client.post("/api/auth/cadastro/", CADASTRO, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertNotIn("senha", r.json())
        self.assertEqual(Usuario.objects.get().perfil.nome, "USUARIO")

    def test_cadastro_email_duplicado(self):
        self.client.post("/api/auth/cadastro/", CADASTRO, format="json")
        r = self.client.post("/api/auth/cadastro/", CADASTRO, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["erro"], "Requisição inválida")

    def test_cadastro_validacoes(self):
        for campo, valor in (("telefone", "123"), ("senha", "123"), ("email", "invalido"), ("nome", "ab")):
            r = self.client.post("/api/auth/cadastro/", {**CADASTRO, campo: valor}, format="json")
            self.assertEqual(r.status_code, 400, campo)
            self.assertIn(campo, r.json()["detalhes"])

    def test_cadastro_nao_aceita_escalar_perfil(self):
        self.client.post("/api/auth/cadastro/", {**CADASTRO, "perfil": "ADMIN", "is_staff": True}, format="json")
        u = Usuario.objects.get()
        self.assertEqual(u.perfil.nome, "USUARIO")
        self.assertFalse(u.is_staff)

    def test_login_logout_refresh(self):
        self.criar_usuario("a@email.com")
        r = self.client.post("/api/auth/login/", {"email": "a@email.com", "senha": SENHA}, format="json")
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertEqual(d["usuario"]["perfil"], "USUARIO")
        self.assertEqual(self.client.post("/api/auth/refresh/", {"refresh": d["refresh"]}, format="json").status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + d["access"])
        self.assertEqual(self.client.post("/api/auth/logout/", {"refresh": d["refresh"]}, format="json").status_code, 204)
        self.client.credentials()
        self.assertEqual(self.client.post("/api/auth/refresh/", {"refresh": d["refresh"]}, format="json").status_code, 401)

    def test_login_errado_401_e_historico(self):
        u = self.criar_usuario("a@email.com")
        r = self.client.post("/api/auth/login/", {"email": "a@email.com", "senha": "errada"}, format="json")
        self.assertEqual(r.status_code, 401)
        self.client.post("/api/auth/login/", {"email": "a@email.com", "senha": SENHA}, format="json",
                         HTTP_USER_AGENT="Mozilla/5.0 (Windows NT 10.0) Chrome/120 Safari/537")
        h = list(HistoricoLogin.objects.order_by("id"))
        self.assertEqual([x.status for x in h], ["FALHA", "SUCESSO"])
        self.assertEqual(h[1].usuario, u)
        self.assertEqual((h[1].sistema_operacional, h[1].navegador, h[1].dispositivo), ("Windows", "Chrome", "Computador"))

    def test_login_throttling(self):
        for _ in range(10):
            self.client.post("/api/auth/login/", {"email": "x@email.com", "senha": "x"}, format="json")
        r = self.client.post("/api/auth/login/", {"email": "x@email.com", "senha": "x"}, format="json")
        self.assertEqual(r.status_code, 429)
        self.assertEqual(r.json()["status"], 429)

    def test_me_requer_token_e_edita(self):
        self.assertEqual(self.client.get("/api/usuarios/me/").status_code, 401)
        u = self.criar_usuario()
        self.logar(u)
        r = self.client.patch("/api/usuarios/me/", {"nome": "Novo Nome", "perfil": "ADMIN"}, format="json")
        self.assertEqual(r.status_code, 200)
        u.refresh_from_db()
        self.assertEqual((u.nome, u.perfil.nome), ("Novo Nome", "USUARIO"))
        self.assertEqual(self.client.delete("/api/usuarios/me/").status_code, 204)

    def test_json_malformado_e_rota_inexistente(self):
        r = self.client.post("/api/auth/login/", "{ruim", content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get("/api/nao-existe/").status_code, 404)


class RecuperarSenhaTests(BaseAPITestCase):
    def pedir_codigo(self, email):
        self.client.post("/api/auth/esqueci-senha/", {"email": email}, format="json")
        return re.search(r"\b(\d{6})\b", mail.outbox[-1].body).group(1)

    def test_fluxo_completo(self):
        u = self.criar_usuario("a@email.com")
        codigo = self.pedir_codigo("a@email.com")
        r = self.client.post("/api/auth/redefinir-senha/",
                             {"email": "a@email.com", "codigo": codigo, "nova_senha": "OutraSenha@2026"}, format="json")
        self.assertEqual(r.status_code, 200)
        u.refresh_from_db()
        self.assertTrue(u.check_password("OutraSenha@2026"))
        # código é de uso único
        r = self.client.post("/api/auth/redefinir-senha/",
                             {"email": "a@email.com", "codigo": codigo, "nova_senha": "MaisOutra@2026"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_email_inexistente_nao_revela(self):
        r = self.client.post("/api/auth/esqueci-senha/", {"email": "nao@existe.com"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)

    def test_codigo_errado_e_senha_fraca(self):
        self.criar_usuario("a@email.com")
        codigo = self.pedir_codigo("a@email.com")
        errado = "000000" if codigo != "000000" else "111111"
        r = self.client.post("/api/auth/redefinir-senha/",
                             {"email": "a@email.com", "codigo": errado, "nova_senha": "OutraSenha@2026"}, format="json")
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/auth/redefinir-senha/",
                             {"email": "a@email.com", "codigo": codigo, "nova_senha": "123"}, format="json")
        self.assertEqual(r.status_code, 400)


class AdminTests(BaseAPITestCase):
    def test_rotas_admin_negadas_para_usuario_e_anonimo(self):
        for url in ("/api/admin/usuarios/", "/api/admin/logins/", "/api/admin/logins/resumo/"):
            self.assertEqual(self.client.get(url).status_code, 401, url)
        self.logar(self.criar_usuario())
        for url in ("/api/admin/usuarios/", "/api/admin/logins/", "/api/admin/logins/resumo/"):
            self.assertEqual(self.client.get(url).status_code, 403, url)

    def test_admin_lista_filtra_e_altera_usuarios(self):
        adm = self.criar_usuario("adm@email.com", admin=True)
        u = self.criar_usuario("u@email.com", nome="Joana Souza")
        self.logar(adm)
        r = self.client.get("/api/admin/usuarios/?search=joana")
        self.assertEqual(r.json()["count"], 1)
        self.assertEqual(self.client.get("/api/admin/usuarios/?perfil=ADMIN").json()["count"], 1)
        r = self.client.patch(f"/api/admin/usuarios/{u.id}/", {"perfil": "ADMIN"}, format="json")
        self.assertEqual(r.status_code, 200)
        u.refresh_from_db()
        self.assertTrue(u.eh_admin and u.is_staff)

    def test_admin_nao_exclui_nem_rebaixa_a_si_mesmo(self):
        adm = self.criar_usuario("adm@email.com", admin=True)
        self.logar(adm)
        self.assertEqual(self.client.delete(f"/api/admin/usuarios/{adm.id}/").status_code, 403)
        r = self.client.patch(f"/api/admin/usuarios/{adm.id}/", {"perfil": "USUARIO"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_admin_exclui_outro_usuario(self):
        self.logar(self.criar_usuario("adm@email.com", admin=True))
        u = self.criar_usuario("u@email.com")
        self.assertEqual(self.client.delete(f"/api/admin/usuarios/{u.id}/").status_code, 204)

    def test_historico_e_resumo(self):
        adm = self.criar_usuario("adm@email.com", admin=True)
        self.client.post("/api/auth/login/", {"email": "adm@email.com", "senha": SENHA}, format="json")
        self.client.post("/api/auth/login/", {"email": "adm@email.com", "senha": "errada"}, format="json")
        self.logar(adm)
        self.assertEqual(self.client.get("/api/admin/logins/").json()["count"], 2)
        self.assertEqual(self.client.get("/api/admin/logins/?status=FALHA").json()["count"], 1)
        self.assertEqual(self.client.get("/api/admin/logins/?status=XYZ").status_code, 400)
        self.assertEqual(self.client.get("/api/admin/logins/?data_inicio=ontem").status_code, 400)
        r = self.client.get("/api/admin/logins/resumo/").json()
        self.assertEqual((r["total_logins"], r["sucessos"], r["falhas"]), (2, 1, 1))
        self.assertEqual(self.client.get("/api/admin/logins/resumo/?dias=0").status_code, 400)

    def test_saude_publica(self):
        self.assertEqual(self.client.get("/api/saude/").json(), {"status": "ok"})
