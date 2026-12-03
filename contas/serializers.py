import re

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from common.fields import SerializerEstrito, StrictCharField

from .models import HistoricoLogin, Perfil, Usuario


def validar_telefone(valor):
    digitos = re.sub(r"\D", "", valor)
    if digitos.startswith("55") and len(digitos) > 11:
        digitos = digitos[2:]
    if len(digitos) not in (10, 11):
        raise serializers.ValidationError("Informe um telefone brasileiro válido com DDD.")
    return valor.strip()


class UsuarioSerializer(SerializerEstrito):
    perfil = serializers.CharField(source="perfil.nome", read_only=True)

    class Meta:
        model = Usuario
        fields = ["id", "nome", "email", "telefone", "perfil", "criado_em"]
        read_only_fields = ["id", "email", "perfil", "criado_em"]

    def validate_telefone(self, value):
        return validar_telefone(value)


class CadastroSerializer(SerializerEstrito):
    senha = StrictCharField(write_only=True, style={"input_type": "password"})

    class Meta:
        model = Usuario
        fields = ["id", "nome", "email", "telefone", "senha"]
        read_only_fields = ["id"]

    def validate_nome(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError("O nome precisa ter pelo menos 3 caracteres.")
        return value.strip()

    def validate_email(self, value):
        value = value.lower()
        if Usuario.objects.filter(email=value).exists():
            raise serializers.ValidationError("Este e-mail já está cadastrado.")
        return value

    def validate_telefone(self, value):
        return validar_telefone(value)

    def validate_senha(self, value):
        validate_password(value)
        return value

    def create(self, dados):
        return Usuario.objects.create_user(
            email=dados["email"],
            password=dados["senha"],
            nome=dados["nome"],
            telefone=dados["telefone"],
        )


class LoginSerializer(TokenObtainPairSerializer):
    """Login com {"email", "senha"} -> access + refresh + dados do usuário."""

    username_field = "email"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["senha"] = serializers.CharField(write_only=True, style={"input_type": "password"})
        self.fields.pop("password", None)

    def validate(self, attrs):
        attrs["password"] = attrs.pop("senha")
        dados = super().validate(attrs)
        dados["usuario"] = UsuarioSerializer(self.user).data
        return dados

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["perfil"] = user.perfil.nome
        return token


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class AdminUsuarioSerializer(SerializerEstrito):
    perfil = serializers.SlugRelatedField(slug_field="nome", queryset=Perfil.objects.all())

    class Meta:
        model = Usuario
        fields = ["id", "nome", "email", "telefone", "perfil", "is_active", "criado_em"]
        read_only_fields = ["id", "email", "criado_em"]

    def validate_telefone(self, value):
        return validar_telefone(value)

    def validate(self, data):
        usuario = self.instance
        request = self.context.get("request")
        if usuario and request and usuario.pk == request.user.pk:
            perfil = data.get("perfil")
            if data.get("is_active") is False or (perfil and perfil.nome != Perfil.ADMIN):
                raise serializers.ValidationError(
                    "Você não pode desativar nem rebaixar a sua própria conta."
                )
        return data

    def update(self, instance, validated_data):
        usuario = super().update(instance, validated_data)
        usuario.is_staff = usuario.perfil.nome == Perfil.ADMIN
        usuario.save(update_fields=["is_staff"])
        return usuario


class HistoricoLoginSerializer(serializers.ModelSerializer):
    usuario_nome = serializers.CharField(source="usuario.nome", read_only=True, default="")
    usuario_email = serializers.SerializerMethodField()

    class Meta:
        model = HistoricoLogin
        fields = [
            "id", "usuario", "usuario_nome", "usuario_email", "ip", "sistema_operacional",
            "navegador", "dispositivo", "localizacao", "status", "data_hora",
        ]

    def get_usuario_email(self, obj) -> str:
        return obj.usuario.email if obj.usuario else obj.email_tentativa


class EsqueciSenhaSerializer(serializers.Serializer):
    email = serializers.EmailField()


class RedefinirSenhaSerializer(serializers.Serializer):
    email = serializers.EmailField()
    codigo = serializers.CharField(min_length=6, max_length=6)
    nova_senha = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate_nova_senha(self, value):
        validate_password(value)
        return value
