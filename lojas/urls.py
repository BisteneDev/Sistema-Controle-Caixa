from django.urls import path

from .views import LojaCreateView, LojaDeleteView, LojaListView, LojaUpdateView, MinhaLojaUpdateView

app_name = 'lojas'

urlpatterns = [
    path('', LojaListView.as_view(), name='loja_list'),
    path('nova/', LojaCreateView.as_view(), name='loja_create'),
    path('<int:pk>/editar/', LojaUpdateView.as_view(), name='loja_update'),
    path('<int:pk>/excluir/', LojaDeleteView.as_view(), name='loja_delete'),
    path('minha/', MinhaLojaUpdateView.as_view(), name='minha_loja'),
]
