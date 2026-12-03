from django.db import models


class Depoimento(models.Model):
    nome = models.CharField(max_length=100)
    profissao = models.CharField(max_length=120)
    mensagem = models.TextField(max_length=2000)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em", "-id"]

    def __str__(self):
        return f"{self.nome} ({self.profissao})"
