from django.contrib import admin

from .models import Depoimento


@admin.register(Depoimento)
class DepoimentoAdmin(admin.ModelAdmin):
    list_display = ["nome", "profissao", "criado_em"]
    search_fields = ["nome", "profissao"]
