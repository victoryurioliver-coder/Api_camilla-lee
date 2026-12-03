from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.utils import timezone


class Perfil(models.Model):
    ADMIN = "ADMIN"
    USUARIO = "USUARIO"

    nome = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nome


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def _perfil(self, nome):
        perfil, _ = Perfil.objects.get_or_create(nome=nome)
        return perfil

    def create_user(self, email, password, nome, telefone, perfil=None, **extra):
        if not email:
            raise ValueError("O e-mail é obrigatório.")
        usuario = self.model(
            email=self.normalize_email(email).lower(),
            nome=nome,
            telefone=telefone,
            perfil=perfil or self._perfil(Perfil.USUARIO),
            **extra,
        )
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, email, password, nome, telefone, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self.create_user(
            email, password, nome, telefone, perfil=self._perfil(Perfil.ADMIN), **extra
        )


class Usuario(AbstractBaseUser, PermissionsMixin):
    perfil = models.ForeignKey(Perfil, on_delete=models.PROTECT, related_name="usuarios")
    nome = models.CharField(max_length=120)
    email = models.EmailField(max_length=180, unique=True)
    telefone = models.CharField(max_length=30)
    criado_em = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UsuarioManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nome", "telefone"]

    def __str__(self):
        return f"{self.nome} <{self.email}>"

    @property
    def eh_admin(self):
        return self.perfil.nome == Perfil.ADMIN


class CodigoRedefinicaoSenha(models.Model):
    """Código de 6 dígitos, de uso único e com prazo de validade."""

    email = models.EmailField(db_index=True)
    codigo = models.CharField(max_length=6)
    expira_em = models.DateTimeField()
    utilizado = models.BooleanField(default=False)

    def __str__(self):
        return f"código para {self.email} (utilizado={self.utilizado})"


class HistoricoLogin(models.Model):
    class Status(models.TextChoices):
        SUCESSO = "SUCESSO", "Sucesso"
        FALHA = "FALHA", "Falha"

    usuario = models.ForeignKey(
        Usuario, null=True, blank=True, on_delete=models.SET_NULL, related_name="historico_logins"
    )
    email_tentativa = models.CharField(max_length=180, blank=True, default="")
    ip = models.CharField(max_length=45, blank=True, default="")
    sistema_operacional = models.CharField(max_length=100, blank=True, default="")
    navegador = models.CharField(max_length=100, blank=True, default="")
    dispositivo = models.CharField(max_length=150, blank=True, default="")
    localizacao = models.CharField(max_length=150, blank=True, default="")
    status = models.CharField(max_length=20, choices=Status.choices)
    data_hora = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-data_hora", "-id"]

    def __str__(self):
        return f"{self.status} em {self.data_hora:%d/%m/%Y %H:%M}"
