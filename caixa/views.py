from datetime import datetime, timedelta
from io import BytesIO
from urllib.parse import urlencode

from django.db.models import Count, DecimalField, F, Sum, Value
from django.db.models.functions import Coalesce
from django.http import HttpResponse
from django.utils import timezone
from django.views.generic import TemplateView, View
from openpyxl import Workbook
from openpyxl.styles import Font

from lojacontrol.access import FullAccessRequiredMixin
from lojacontrol.roles import get_user_store

from produtos.models import Produto
from vendas.models import ItemVenda, Venda


class CaixaReportMixin:
    periodos_validos = {'hoje', '7dias', 'mes', 'personalizado'}

    def get_periodo(self):
        periodo = self.request.GET.get('periodo', 'mes')
        if periodo not in self.periodos_validos:
            periodo = 'mes'
        return periodo

    def get_intervalo_datas(self):
        hoje = timezone.localdate()
        periodo = self.get_periodo()
        data_inicial = None
        data_final = None

        if periodo == 'hoje':
            data_inicial = hoje
            data_final = hoje
        elif periodo == '7dias':
            data_inicial = hoje - timedelta(days=6)
            data_final = hoje
        elif periodo == 'mes':
            data_inicial = hoje.replace(day=1)
            data_final = hoje
        else:
            data_inicial = self._parse_date(self.request.GET.get('data_inicial')) or hoje.replace(day=1)
            data_final = self._parse_date(self.request.GET.get('data_final')) or hoje
            if data_inicial > data_final:
                data_inicial, data_final = data_final, data_inicial

        return periodo, data_inicial, data_final

    def _parse_date(self, valor):
        if not valor:
            return None
        try:
            return datetime.strptime(valor, '%Y-%m-%d').date()
        except ValueError:
            return None

    def get_periodo_label(self, periodo, data_inicial, data_final):
        if periodo == 'hoje':
            return 'Hoje'
        if periodo == '7dias':
            return 'Últimos 7 dias'
        if periodo == 'mes':
            return 'Este mês'
        return f'{data_inicial.strftime("%d/%m/%Y")} até {data_final.strftime("%d/%m/%Y")}'

    def get_querystring(self, periodo, data_inicial, data_final):
        return urlencode(
            {
                'periodo': periodo,
                'data_inicial': data_inicial.isoformat(),
                'data_final': data_final.isoformat(),
            }
        )

    def build_report_context(self):
        hoje = timezone.localdate()
        periodo, data_inicial, data_final = self.get_intervalo_datas()
        loja = get_user_store(self.request.user)
        vendas = Venda.objects.filter(
            loja=loja,
            status=Venda.Status.FINALIZADA,
            data_venda__date__gte=data_inicial,
            data_venda__date__lte=data_final,
        ).select_related('cliente', 'vendedor')

        total_vendas = vendas.count()
        faturamento_total = vendas.aggregate(
            total=Coalesce(Sum('total'), Value(0, output_field=DecimalField(max_digits=10, decimal_places=2)))
        )['total']
        ticket_medio = faturamento_total / total_vendas if total_vendas else 0

        produtos_mais_vendidos = (
            ItemVenda.objects.filter(
                venda__loja=loja,
                venda__status=Venda.Status.FINALIZADA,
                venda__data_venda__date__gte=data_inicial,
                venda__data_venda__date__lte=data_final,
            )
            .values('produto__nome', 'produto__sku')
            .annotate(
                quantidade_total=Coalesce(Sum('quantidade'), 0),
                faturamento_total=Coalesce(
                    Sum('subtotal'),
                    Value(0, output_field=DecimalField(max_digits=10, decimal_places=2)),
                ),
            )
            .order_by('-quantidade_total', '-faturamento_total')[:10]
        )

        estoque_baixo = Produto.objects.filter(loja=loja, ativo=True, estoque_atual__lte=F('estoque_minimo')).order_by(
            'estoque_atual', 'nome'
        )[:10]

        formas_pagamento = (
            vendas.values('forma_pagamento')
            .annotate(
                quantidade=Count('id'),
                total=Coalesce(Sum('total'), Value(0, output_field=DecimalField(max_digits=10, decimal_places=2))),
            )
            .order_by('-total')
        )

        return {
            'titulo_pagina': 'Caixa e relatórios',
            'hoje': hoje,
            'periodo': periodo,
            'periodo_label': self.get_periodo_label(periodo, data_inicial, data_final),
            'data_inicial': data_inicial,
            'data_final': data_final,
            'total_vendas_periodo': total_vendas,
            'faturamento_periodo': faturamento_total,
            'ticket_medio': ticket_medio,
            'produtos_mais_vendidos': produtos_mais_vendidos,
            'estoque_baixo': estoque_baixo,
            'formas_pagamento': formas_pagamento,
            'vendas_periodo': vendas.order_by('-data_venda'),
            'filtros_querystring': self.get_querystring(periodo, data_inicial, data_final),
        }


class CaixaResumoView(FullAccessRequiredMixin, CaixaReportMixin, TemplateView):
    template_name = 'caixa/resumo.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.build_report_context())
        return context


class CaixaPrintView(FullAccessRequiredMixin, CaixaReportMixin, TemplateView):
    template_name = 'caixa/print.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.build_report_context())
        return context


class CaixaExcelExportView(FullAccessRequiredMixin, CaixaReportMixin, View):
    def get(self, request, *args, **kwargs):
        context = self.build_report_context()
        workbook = Workbook()

        resumo_sheet = workbook.active
        resumo_sheet.title = 'Resumo'
        resumo_sheet.append(['Relatório LojaControl'])
        resumo_sheet.append(['Período', context['periodo_label']])
        resumo_sheet.append(['Data inicial', context['data_inicial'].strftime('%d/%m/%Y')])
        resumo_sheet.append(['Data final', context['data_final'].strftime('%d/%m/%Y')])
        resumo_sheet.append(['Total de vendas', context['total_vendas_periodo']])
        resumo_sheet.append(['Faturamento', float(context['faturamento_periodo'])])
        resumo_sheet.append(['Ticket médio', float(context['ticket_medio']) if context['ticket_medio'] else 0])

        vendas_sheet = workbook.create_sheet('Vendas')
        vendas_sheet.append(['Venda', 'Data', 'Responsável', 'Cliente', 'Pagamento', 'Status', 'Total'])
        for venda in context['vendas_periodo']:
            vendas_sheet.append(
                [
                    venda.pk,
                    timezone.localtime(venda.data_venda).strftime('%d/%m/%Y %H:%M'),
                    venda.vendedor.get_full_name() or venda.vendedor.username if venda.vendedor else '-',
                    str(venda.cliente or 'Consumidor final'),
                    venda.get_forma_pagamento_display(),
                    venda.get_status_display(),
                    float(venda.total),
                ]
            )

        produtos_sheet = workbook.create_sheet('Produtos mais vendidos')
        produtos_sheet.append(['Produto', 'SKU', 'Quantidade', 'Faturamento'])
        for item in context['produtos_mais_vendidos']:
            produtos_sheet.append(
                [
                    item['produto__nome'],
                    item['produto__sku'],
                    item['quantidade_total'],
                    float(item['faturamento_total']),
                ]
            )

        pagamentos_sheet = workbook.create_sheet('Pagamentos')
        pagamentos_sheet.append(['Forma de pagamento', 'Quantidade', 'Total'])
        for item in context['formas_pagamento']:
            pagamentos_sheet.append(
                [
                    Venda.FormaPagamento(item['forma_pagamento']).label,
                    item['quantidade'],
                    float(item['total']),
                ]
            )

        estoque_sheet = workbook.create_sheet('Estoque baixo')
        estoque_sheet.append(['Produto', 'SKU', 'Estoque atual', 'Estoque mínimo'])
        for produto in context['estoque_baixo']:
            estoque_sheet.append([produto.nome, produto.sku, produto.estoque_atual, produto.estoque_minimo])

        for sheet in workbook.worksheets:
            for cell in sheet[1]:
                cell.font = Font(bold=True)
            self._ajustar_largura(sheet)

        arquivo = BytesIO()
        workbook.save(arquivo)
        arquivo.seek(0)

        nome_arquivo = f"relatório-caixa-{context['data_inicial'].isoformat()}-{context['data_final'].isoformat()}.xlsx"
        response = HttpResponse(
            arquivo.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = f'attachment; filename="{nome_arquivo}"'
        return response

    def _ajustar_largura(self, sheet):
        for column_cells in sheet.columns:
            max_length = 0
            column_letter = column_cells[0].column_letter
            for cell in column_cells:
                valor = '' if cell.value is None else str(cell.value)
                if len(valor) > max_length:
                    max_length = len(valor)
            sheet.column_dimensions[column_letter].width = min(max_length + 2, 30)
