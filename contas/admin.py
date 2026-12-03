from django.contrib import admin

from .models import CodigoRedefinicaoSenha, HistoricoLogin, Perfil, Usuario

admin.site.register(Perfil)


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ["email", "nome", "perfil", "is_active"]
    list_filter = ["perfil", "is_active"]
    search_fields = ["email", "nome"]
    exclude = ["password"]


@admin.register(HistoricoLogin)
class HistoricoLoginAdmin(admin.ModelAdmin):
    list_display = ["data_hora", "usuario", "email_tentativa", "status", "ip", "navegador"]
    list_filter = ["status"]


admin.site.register(CodigoRedefinicaoSenha)
