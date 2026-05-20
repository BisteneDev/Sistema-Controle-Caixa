from django import forms

from .models import Produto


class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = [
            'nome',
            'sku',
            'categoria',
            'descricao',
            'preco_compra',
            'preco_venda',
            'estoque_atual',
            'estoque_minimo',
            'imagem',
            'imagem_url',
            'ativo',
        ]
        labels = {
            'descricao': 'Descrição',
            'preco_compra': 'Preço de compra',
            'preco_venda': 'Preço de venda',
            'estoque_atual': 'Estoque atual',
            'estoque_minimo': 'Estoque mínimo',
            'imagem_url': 'Imagem por URL',
        }
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome do produto'}),
            'sku': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'SKU-001'}),
            'categoria': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Categoria'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Detalhes do produto'}),
            'preco_compra': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'preco_venda': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'estoque_atual': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'estoque_minimo': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'imagem': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'imagem_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'checkbox-input'}),
        }
