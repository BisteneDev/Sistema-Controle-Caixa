from django.contrib import admin

from .models import Produto


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'loja', 'sku', 'categoria', 'preco_venda', 'estoque_atual', 'ativo')
    search_fields = ('nome', 'sku', 'categoria', 'loja__nome')
    list_filter = ('ativo', 'categoria', 'loja')

# Register your models here.
