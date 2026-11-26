from rest_framework import serializers
from .models import Mensagem


class MensagemSerializer(serializers.ModelSerializer):

    class Meta:
        model = Mensagem
        fields = '__all__'
        read_only_fields = ['id', 'criado_em']

    def validate_nome(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "O nome precisa ter pelo menos 3 caracteres."
            )
        return value.strip()
    
    def validate_mensagem(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError(
                "A mensagem precisa ter pelo menos 10 caracteres."
        )
        return value.strip() 
     
    def validate(self, data):
         nome = data.get('nome', '')
         mensagem = data.get('mensagem', '')

         if nome.strip().lower() == mensagem.strip().lower():
          raise serializers.ValidationError(
            "O nome e a mensagem não podem ser iguais."
        )

         return data