from django.urls import path

from .views import CaixaExcelExportView, CaixaPrintView, CaixaResumoView

app_name = 'caixa'

urlpatterns = [
    path('', CaixaResumoView.as_view(), name='resumo'),
    path('imprimir/', CaixaPrintView.as_view(), name='print'),
    path('exportar/excel/', CaixaExcelExportView.as_view(), name='excel'),
]
