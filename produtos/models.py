from decimal import Decimal

from django.db import models

from lojas.models import Loja


class Produto(models.Model):
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='produtos', null=True, blank=True)
    nome = models.CharField(max_length=150)
    sku = models.CharField(max_length=30)
    categoria = models.CharField(max_length=100, blank=True)
    descricao = models.TextField(blank=True)
    preco_compra = models.DecimalField(max_digits=10, decimal_places=2)
    preco_venda = models.DecimalField(max_digits=10, decimal_places=2)
    estoque_atual = models.PositiveIntegerField(default=0)
    estoque_minimo = models.PositiveIntegerField(default=0)
    imagem = models.ImageField(upload_to='produtos/', blank=True, null=True)
    imagem_url = models.URLField(blank=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nome']
        verbose_name = 'Produto'
        verbose_name_plural = 'Produtos'
        constraints = [
            models.UniqueConstraint(fields=['loja', 'sku'], name='unique_sku_por_loja'),
        ]

    def __str__(self):
        return f'{self.nome} ({self.sku})'

    @property
    def estoque_baixo(self):
        return self.estoque_atual <= self.estoque_minimo

    @property
    def margem_lucro(self):
        if self.preco_compra == 0:
            return Decimal('0.00')
        return self.preco_venda - self.preco_compra

    @property
    def imagem_preview(self):
        if self.imagem:
            return self.imagem.url
        if self.imagem_url:
            return self.imagem_url
        return ''
