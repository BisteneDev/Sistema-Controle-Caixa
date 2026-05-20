from django.contrib import admin

from .models import ItemVenda, Venda


class ItemVendaInline(admin.TabularInline):
    model = ItemVenda
    extra = 1


@admin.register(Venda)
class VendaAdmin(admin.ModelAdmin):
    list_display = ('id', 'loja', 'vendedor', 'cliente', 'data_venda', 'forma_pagamento', 'status', 'total')
    list_filter = ('loja', 'forma_pagamento', 'status', 'data_venda')
    search_fields = ('id', 'cliente__nome', 'vendedor__username', 'vendedor__first_name', 'loja__nome')
    inlines = [ItemVendaInline]
