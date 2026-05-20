from django.urls import path

from .views import FuncionarioCreateView, FuncionarioListView

app_name = 'funcionarios'

urlpatterns = [
    path('', FuncionarioListView.as_view(), name='funcionario_list'),
    path('novo/', FuncionarioCreateView.as_view(), name='funcionario_create'),
]
