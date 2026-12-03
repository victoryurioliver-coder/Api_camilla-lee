from rest_framework import serializers

from common.fields import SerializerEstrito

from .models import Depoimento


class DepoimentoSerializer(SerializerEstrito):
    class Meta:
        model = Depoimento
        fields = ["id", "nome", "profissao", "mensagem", "criado_em"]
        read_only_fields = ["id", "criado_em"]

    def validate_nome(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError("O nome precisa ter pelo menos 3 caracteres.")
        return value.strip()

    def validate_mensagem(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError("O depoimento precisa ter pelo menos 10 caracteres.")
        return value.strip()
