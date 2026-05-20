from django.contrib.auth import get_user_model
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView

from lojacontrol.access import StoreManagerRequiredMixin
from lojacontrol.roles import get_user_store

from .forms import FuncionarioCreateForm

User = get_user_model()


class FuncionarioListView(StoreManagerRequiredMixin, ListView):
    template_name = 'funcionarios/funcionario_list.html'
    context_object_name = 'funcionarios'

    def get_queryset(self):
        loja = get_user_store(self.request.user)
        return User.objects.filter(perfil__loja=loja, perfil__papel='funcionario').order_by('first_name', 'username')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Funcionários'
        return context


class FuncionarioCreateView(StoreManagerRequiredMixin, SuccessMessageMixin, CreateView):
    template_name = 'funcionarios/funcionario_form.html'
    form_class = FuncionarioCreateForm
    success_url = reverse_lazy('funcionarios:funcionario_list')
    success_message = 'Funcionário cadastrado com sucesso.'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['loja'] = get_user_store(self.request.user)
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Novo funcionário'
        context['titulo_bloco'] = 'Cadastrar funcionário de vendas'
        return context
