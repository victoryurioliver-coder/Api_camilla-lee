from rest_framework import serializers

from common.fields import SerializerEstrito, StrictCharField

from .models import Mensagem


class MensagemSerializer(SerializerEstrito):
    nome = StrictCharField(max_length=100, required=False, allow_blank=True)
    usuario = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Mensagem
        fields = ["id", "usuario", "nome", "servico", "mensagem", "criado_em"]
        read_only_fields = ["id", "usuario", "criado_em"]

    def validate_nome(self, value):
        value = value.strip()
        if value and len(value) < 3:
            raise serializers.ValidationError("O nome precisa ter pelo menos 3 caracteres.")
        return value

    def validate_mensagem(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError("A mensagem precisa ter pelo menos 10 caracteres.")
        return value.strip()

    def validate(self, data):
        nome = data.get("nome", "")
        if nome and nome.lower() == data.get("mensagem", "").lower():
            raise serializers.ValidationError("O nome e a mensagem não podem ser iguais.")
        return data
