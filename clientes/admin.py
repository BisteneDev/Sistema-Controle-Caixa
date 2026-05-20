from django.contrib import admin

from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nome', 'loja', 'telefone', 'email', 'cidade', 'estado')
    search_fields = ('nome', 'telefone', 'email', 'loja__nome')

# Register your models here.
