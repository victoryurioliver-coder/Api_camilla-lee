from django.contrib import admin

from .models import Mensagem


@admin.register(Mensagem)
class MensagemAdmin(admin.ModelAdmin):
    list_display = ["nome", "servico", "usuario", "criado_em"]
    list_filter = ["servico"]
    search_fields = ["nome", "mensagem"]
