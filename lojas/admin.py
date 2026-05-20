from django.contrib import admin

from .models import Loja, PerfilUsuario


@admin.register(Loja)
class LojaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'ativa', 'criado_em')
    search_fields = ('nome',)
    list_filter = ('ativa',)


@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'loja', 'papel')
    search_fields = ('usuario__username', 'usuario__first_name', 'loja__nome')
    list_filter = ('papel', 'loja')
