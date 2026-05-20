from decimal import Decimal
from datetime import timedelta

from django.db.models import DecimalField, F, Sum, Value
from django.db.models.functions import Coalesce, TruncDate
from django.utils import timezone
from django.views.generic import TemplateView

from lojacontrol.access import FullAccessRequiredMixin
from lojacontrol.roles import get_user_store

from clientes.models import Cliente
from produtos.models import Produto
from vendas.models import ItemVenda, Venda


class DashboardView(FullAccessRequiredMixin, TemplateView):
    template_name = 'dashboard/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        hoje = timezone.localdate()
        inicio_mes = hoje.replace(day=1)
        ultimos_7_dias = [hoje - timedelta(days=offset) for offset in range(6, -1, -1)]
        loja = get_user_store(self.request.user)
        vendas_finalizadas = Venda.objects.filter(loja=loja, status=Venda.Status.FINALIZADA)

        vendas_dia = vendas_finalizadas.filter(data_venda__date=hoje)
        vendas_mes = vendas_finalizadas.filter(data_venda__date__gte=inicio_mes)
        vendas_por_dia = (
            vendas_finalizadas.filter(data_venda__date__gte=ultimos_7_dias[0])
            .annotate(dia=TruncDate('data_venda'))
            .values('dia')
            .annotate(total=Coalesce(Sum('total'), Value(0, output_field=DecimalField(max_digits=10, decimal_places=2))))
        )
        mapa_vendas = {item['dia']: item['total'] for item in vendas_por_dia}

        grafico = []
        maior_total = max((mapa_vendas.get(dia, Decimal('0.00')) for dia in ultimos_7_dias), default=Decimal('1.00'))
        if maior_total == 0:
            maior_total = Decimal('1.00')

        for dia in ultimos_7_dias:
            total = mapa_vendas.get(dia, Decimal('0.00'))
            grafico.append(
                {
                    'label': dia.strftime('%d/%m'),
                    'total': total,
                    'altura': max(10, int((total / maior_total) * 100)) if total else 10,
                }
            )

        produtos_top = (
            ItemVenda.objects.filter(venda__loja=loja, venda__status=Venda.Status.FINALIZADA)
            .values('produto__nome')
            .annotate(quantidade_total=Coalesce(Sum('quantidade'), 0))
            .order_by('-quantidade_total', 'produto__nome')[:5]
        )

        context.update(
            {
                'titulo_pagina': 'Dashboard',
                'total_produtos': Produto.objects.filter(loja=loja).count(),
                'total_clientes': Cliente.objects.filter(loja=loja).count(),
                'total_vendas': vendas_finalizadas.count(),
                'vendas_hoje': vendas_dia.count(),
                'faturamento_hoje': vendas_dia.aggregate(
                    total=Coalesce(Sum('total'), Value(0, output_field=DecimalField(max_digits=10, decimal_places=2)))
                )['total'],
                'faturamento_mes': vendas_mes.aggregate(
                    total=Coalesce(Sum('total'), Value(0, output_field=DecimalField(max_digits=10, decimal_places=2)))
                )['total'],
                'estoque_baixo': Produto.objects.filter(loja=loja, ativo=True, estoque_atual__lte=F('estoque_minimo')).count(),
                'grafico_vendas': grafico,
                'vendas_recentes': Venda.objects.filter(loja=loja).select_related('cliente')[:5],
                'produtos_top': produtos_top,
            }
        )
        return context

# Create your views here.
