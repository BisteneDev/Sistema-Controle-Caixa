from django.urls import path

from .views import VendaCreateView, VendaDeleteView, VendaDetailView, VendaListView, VendaUpdateView

app_name = 'vendas'

urlpatterns = [
    path('', VendaListView.as_view(), name='venda_list'),
    path('nova/', VendaCreateView.as_view(), name='venda_create'),
    path('<int:pk>/', VendaDetailView.as_view(), name='venda_detail'),
    path('<int:pk>/editar/', VendaUpdateView.as_view(), name='venda_update'),
    path('<int:pk>/excluir/', VendaDeleteView.as_view(), name='venda_delete'),
]
