from django.urls import path

from .views import ProdutoCreateView, ProdutoDeleteView, ProdutoListView, ProdutoUpdateView

app_name = 'produtos'

urlpatterns = [
    path('', ProdutoListView.as_view(), name='produto_list'),
    path('novo/', ProdutoCreateView.as_view(), name='produto_create'),
    path('<int:pk>/editar/', ProdutoUpdateView.as_view(), name='produto_update'),
    path('<int:pk>/excluir/', ProdutoDeleteView.as_view(), name='produto_delete'),
]
