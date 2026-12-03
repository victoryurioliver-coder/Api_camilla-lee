from django.conf import settings
from django.db import models


class Servico(models.TextChoices):
    NOIVAS = "NOIVAS", "Noivas"
    AUDIOVISUAL = "AUDIOVISUAL", "Audiovisual"
    CORTE_CABELO = "CORTE_CABELO", "Corte de cabelo"
    CARACTERIZACAO = "CARACTERIZACAO", "Caracterização"
    OUTROS = "OUTROS", "Outros"


class Mensagem(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mensagens"
    )
    nome = models.CharField(max_length=100, blank=True)
    servico = models.CharField(max_length=30, choices=Servico.choices)
    mensagem = models.TextField(max_length=1000)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em", "-id"]

    def __str__(self):
        return f"{self.nome} - {self.servico}"
