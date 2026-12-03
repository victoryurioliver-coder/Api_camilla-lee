from common.testing import BaseAPITestCase

from .models import Mensagem

BODY = {"servico": "NOIVAS", "mensagem": "Quero um orçamento para o meu casamento."}


class MensagemTests(BaseAPITestCase):
    def test_anonimo_nao_le_nem_envia(self):
        self.assertEqual(self.client.get("/api/mensagem/").status_code, 401)
        self.assertEqual(self.client.post("/api/mensagem/", BODY, format="json").status_code, 401)

    def test_usuario_envia_e_nome_vem_do_cadastro(self):
        u = self.criar_usuario(nome="Maria Silva")
        self.logar(u)
        r = self.client.post("/api/mensagem/", BODY, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual((r.json()["nome"], r.json()["usuario"]), ("Maria Silva", u.id))

    def test_usuario_so_ve_as_proprias(self):
        a, b = self.criar_usuario("a@email.com"), self.criar_usuario("b@email.com")
        ma = Mensagem.objects.create(usuario=a, nome="A", **BODY)
        mb = Mensagem.objects.create(usuario=b, nome="B", **BODY)
        self.logar(a)
        self.assertEqual(self.client.get("/api/mensagem/").json()["count"], 1)
        self.assertEqual(self.client.get(f"/api/mensagem/{ma.id}/").status_code, 200)
        self.assertEqual(self.client.get(f"/api/mensagem/{mb.id}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/mensagem/{mb.id}/").status_code, 404)

    def test_admin_ve_todas_e_exclui(self):
        a = self.criar_usuario("a@email.com")
        m = Mensagem.objects.create(usuario=a, nome="A", **BODY)
        self.logar(self.criar_usuario("adm@email.com", admin=True))
        self.assertEqual(self.client.get("/api/mensagem/").json()["count"], 1)
        self.assertEqual(self.client.delete(f"/api/mensagem/{m.id}/").status_code, 204)

    def test_validacoes(self):
        self.logar(self.criar_usuario())
        for dados in ({**BODY, "servico": "XYZ"}, {**BODY, "mensagem": "curta"}, {"servico": "NOIVAS"},
                      {**BODY, "mensagem": 123456789012345}):
            r = self.client.post("/api/mensagem/", dados, format="json")
            self.assertEqual(r.status_code, 400, dados)

    def test_filtros(self):
        u = self.criar_usuario()
        Mensagem.objects.create(usuario=u, nome="X", servico="NOIVAS", mensagem="a" * 12)
        Mensagem.objects.create(usuario=u, nome="Y", servico="OUTROS", mensagem="b" * 12)
        self.logar(u)
        self.assertEqual(self.client.get("/api/mensagem/?servico=OUTROS").json()["count"], 1)
        self.assertEqual(self.client.get("/api/mensagem/?servico=ZZZ").status_code, 400)
        self.assertEqual(self.client.get("/api/mensagem/?search=aaa").json()["count"], 1)
        self.assertEqual(self.client.get("/api/mensagem/?page_size=1").json()["results"].__len__(), 1)
