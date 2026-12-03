from common.testing import BaseAPITestCase

from .models import Depoimento

BODY = {"nome": "Ana Costa", "profissao": "Noiva", "mensagem": "Serviço incrível, recomendo muito!"}


class DepoimentoTests(BaseAPITestCase):
    def test_leitura_publica(self):
        d = Depoimento.objects.create(**BODY)
        self.assertEqual(self.client.get("/api/depoimentos/").json()["count"], 1)
        self.assertEqual(self.client.get(f"/api/depoimentos/{d.id}/").status_code, 200)

    def test_escrita_bloqueada_para_anonimo_e_usuario(self):
        self.assertEqual(self.client.post("/api/depoimentos/", BODY, format="json").status_code, 401)
        self.logar(self.criar_usuario())
        self.assertEqual(self.client.post("/api/depoimentos/", BODY, format="json").status_code, 403)

    def test_admin_gerencia(self):
        self.logar(self.criar_usuario("adm@email.com", admin=True))
        r = self.client.post("/api/depoimentos/", BODY, format="json")
        self.assertEqual(r.status_code, 201)
        pk = r.json()["id"]
        self.assertEqual(self.client.patch(f"/api/depoimentos/{pk}/", {"profissao": "Cliente"}, format="json").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/depoimentos/{pk}/").status_code, 204)
        self.assertEqual(self.client.get(f"/api/depoimentos/{pk}/").status_code, 404)

    def test_validacao_e_busca(self):
        self.logar(self.criar_usuario("adm@email.com", admin=True))
        self.assertEqual(self.client.post("/api/depoimentos/", {**BODY, "profissao": ""}, format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/depoimentos/", {"nome": "Ana"}, format="json").status_code, 400)
        Depoimento.objects.create(**BODY)
        self.assertEqual(self.client.get("/api/depoimentos/?search=noiva").json()["count"], 1)
