from django import forms
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet, inlineformset_factory

from clientes.models import Cliente
from produtos.models import Produto

from .models import ItemVenda, Venda


class VendaForm(forms.ModelForm):
    def __init__(self, *args, loja=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.loja = loja
        if loja is not None:
            self.fields['cliente'].queryset = Cliente.objects.filter(loja=loja).order_by('nome')

    class Meta:
        model = Venda
        fields = ['cliente', 'desconto', 'forma_pagamento', 'status', 'observacao']
        labels = {
            'forma_pagamento': 'Forma de pagamento',
            'observacao': 'Observação',
        }
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-control'}),
            'desconto': forms.NumberInput(attrs={'class': 'form-control js-sale-discount', 'step': '0.01', 'min': '0'}),
            'forma_pagamento': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'observacao': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Observações da venda'}
            ),
        }


class ItemVendaForm(forms.ModelForm):
    preco_unitario = forms.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control js-price-input', 'step': '0.01', 'min': '0'}),
    )

    class Meta:
        model = ItemVenda
        fields = ['produto', 'quantidade', 'preco_unitario']
        labels = {
            'preco_unitario': 'Preço unitário',
        }
        widgets = {
            'produto': forms.Select(attrs={'class': 'form-control js-product-select'}),
            'quantidade': forms.NumberInput(attrs={'class': 'form-control js-quantity-input', 'min': '1'}),
        }

    def __init__(self, *args, loja=None, **kwargs):
        super().__init__(*args, **kwargs)
        queryset = Produto.objects.filter(ativo=True)
        if loja is not None:
            queryset = queryset.filter(loja=loja)
        self.fields['produto'].queryset = queryset.order_by('nome')

    def clean_preco_unitario(self):
        preco = self.cleaned_data.get('preco_unitario')
        produto = self.cleaned_data.get('produto')
        return preco or getattr(produto, 'preco_venda', None)


class BaseItemVendaFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        tem_item = False
        produtos = set()
        for form in self.forms:
            if not hasattr(form, 'cleaned_data'):
                continue
            if form.cleaned_data.get('DELETE'):
                continue

            produto = form.cleaned_data.get('produto')
            quantidade = form.cleaned_data.get('quantidade')
            if produto and quantidade:
                tem_item = True
                if produto.pk in produtos:
                    raise ValidationError('Não repita o mesmo produto na mesma venda.')
                produtos.add(produto.pk)

        if not tem_item:
            raise ValidationError('Adicione pelo menos um item na venda.')


ItemVendaFormSet = inlineformset_factory(
    Venda,
    ItemVenda,
    form=ItemVendaForm,
    formset=BaseItemVendaFormSet,
    extra=1,
    can_delete=True,
)
