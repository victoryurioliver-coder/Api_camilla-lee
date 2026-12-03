import os

from django.core.management.base import BaseCommand, CommandError

from contas.models import Perfil, Usuario


class Command(BaseCommand):
    help = "Cria (ou atualiza) o administrador inicial a partir de ADMIN_EMAIL, ADMIN_SENHA, ADMIN_NOME e ADMIN_TELEFONE."

    def handle(self, *args, **opts):
        email = os.environ.get("ADMIN_EMAIL", "").lower()
        senha = os.environ.get("ADMIN_SENHA", "")
        if not email or not senha:
            raise CommandError("Defina ADMIN_EMAIL e ADMIN_SENHA.")
        nome = os.environ.get("ADMIN_NOME", "Administrador")
        telefone = os.environ.get("ADMIN_TELEFONE", "61999999999")
        perfil, _ = Perfil.objects.get_or_create(nome=Perfil.ADMIN)
        usuario = Usuario.objects.filter(email=email).first()
        if usuario:
            usuario.perfil, usuario.is_staff, usuario.is_superuser = perfil, True, True
            usuario.set_password(senha)
            usuario.save()
            self.stdout.write(f"Administrador {email} atualizado.")
        else:
            Usuario.objects.create_superuser(email=email, password=senha, nome=nome, telefone=telefone)
            self.stdout.write(f"Administrador {email} criado.")
