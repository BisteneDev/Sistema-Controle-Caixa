from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import F, Sum

from clientes.models import Cliente
from lojas.models import Loja
from produtos.models import Produto


class Venda(models.Model):
    class FormaPagamento(models.TextChoices):
        DINHEIRO = 'dinheiro', 'Dinheiro'
        PIX = 'pix', 'PIX'
        CARTAO = 'cartao', 'Cartão'
        CREDIARIO = 'crediario', 'Crediário'

    class Status(models.TextChoices):
        FINALIZADA = 'finalizada', 'Finalizada'
        CANCELADA = 'cancelada', 'Cancelada'

    vendedor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='vendas_realizadas',
    )
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='vendas', null=True, blank=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True, blank=True, related_name='vendas')
    data_venda = models.DateTimeField(auto_now_add=True)
    desconto = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    forma_pagamento = models.CharField(
        max_length=20,
        choices=FormaPagamento.choices,
        default=FormaPagamento.PIX,
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.FINALIZADA)
    estoque_movimentado = models.BooleanField(default=False, editable=False)
    observacao = models.TextField(blank=True)

    class Meta:
        ordering = ['-data_venda']
        verbose_name = 'Venda'
        verbose_name_plural = 'Vendas'

    def __str__(self):
        return f'Venda #{self.pk or "nova"}'

    def recalcular_total(self):
        subtotal = self.itens.aggregate(total=Sum('subtotal'))['total'] or Decimal('0.00')
        total = subtotal - (self.desconto or Decimal('0.00'))
        self.total = total if total > 0 else Decimal('0.00')
        self.save(update_fields=['total'])

    def sincronizar_estoque(self):
        if self.status == self.Status.FINALIZADA and not self.estoque_movimentado:
            itens = list(self.itens.select_related('produto'))
            erros = []
            for item in itens:
                if item.quantidade > item.produto.estoque_atual:
                    erros.append(f'{item.produto.nome}: estoque insuficiente para finalizar.')
            if erros:
                raise ValidationError({'status': erros})

            for item in itens:
                Produto.objects.filter(pk=item.produto_id).update(estoque_atual=F('estoque_atual') - item.quantidade)
            self.estoque_movimentado = True
            self.save(update_fields=['estoque_movimentado'])

        elif self.status == self.Status.CANCELADA and self.estoque_movimentado:
            for item in self.itens.select_related('produto'):
                Produto.objects.filter(pk=item.produto_id).update(estoque_atual=F('estoque_atual') + item.quantidade)
            self.estoque_movimentado = False
            self.save(update_fields=['estoque_movimentado'])

    def delete(self, *args, **kwargs):
        if self.estoque_movimentado:
            for item in self.itens.select_related('produto'):
                Produto.objects.filter(pk=item.produto_id).update(estoque_atual=F('estoque_atual') + item.quantidade)
            self.estoque_movimentado = False
        super().delete(*args, **kwargs)


class ItemVenda(models.Model):
    venda = models.ForeignKey(Venda, on_delete=models.CASCADE, related_name='itens')
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name='itens_vendidos')
    quantidade = models.PositiveIntegerField(default=1)
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0, editable=False)

    class Meta:
        verbose_name = 'Item da venda'
        verbose_name_plural = 'Itens da venda'

    def __str__(self):
        return f'{self.produto.nome} x {self.quantidade}'

    def clean(self):
        if not self.produto_id or not self.quantidade:
            return

        if self.venda_id and not self.venda.estoque_movimentado:
            return

        estoque_disponivel = self.produto.estoque_atual
        if self.pk:
            original = ItemVenda.objects.get(pk=self.pk)
            if original.produto_id == self.produto_id:
                estoque_disponivel += original.quantidade

        if self.quantidade > estoque_disponivel:
            raise ValidationError({'quantidade': 'Quantidade maior que o estoque disponível.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        self.preco_unitario = self.preco_unitario or self.produto.preco_venda
        self.subtotal = Decimal(self.quantidade) * self.preco_unitario

        with transaction.atomic():
            original = None
            if self.pk:
                original = ItemVenda.objects.select_related('produto', 'venda').get(pk=self.pk)

            estoque_ativo = self.venda_id and self.venda.estoque_movimentado
            if estoque_ativo:
                if original:
                    if original.produto_id == self.produto_id:
                        diferenca = self.quantidade - original.quantidade
                        if diferenca:
                            Produto.objects.filter(pk=self.produto_id).update(estoque_atual=F('estoque_atual') - diferenca)
                    else:
                        Produto.objects.filter(pk=original.produto_id).update(estoque_atual=F('estoque_atual') + original.quantidade)
                        Produto.objects.filter(pk=self.produto_id).update(estoque_atual=F('estoque_atual') - self.quantidade)
                else:
                    Produto.objects.filter(pk=self.produto_id).update(estoque_atual=F('estoque_atual') - self.quantidade)

            super().save(*args, **kwargs)
            self.venda.recalcular_total()

    def delete(self, *args, **kwargs):
        venda = self.venda
        with transaction.atomic():
            if venda.estoque_movimentado:
                Produto.objects.filter(pk=self.produto_id).update(estoque_atual=F('estoque_atual') + self.quantidade)
            super().delete(*args, **kwargs)
            venda.recalcular_total()
