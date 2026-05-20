from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from lojacontrol.access import MasterAdminRequiredMixin, StoreManagerRequiredMixin
from lojacontrol.roles import get_user_store, is_master_admin

from .forms import LojaForm, LojaManagerCreateForm
from .models import Loja


class LojaListView(MasterAdminRequiredMixin, ListView):
    model = Loja
    template_name = 'lojas/loja_list.html'
    context_object_name = 'lojas'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Lojas'
        return context


class LojaCreateView(MasterAdminRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = LojaManagerCreateForm
    template_name = 'lojas/loja_create.html'
    success_url = reverse_lazy('lojas:loja_list')
    success_message = 'Loja e gestor cadastrados com sucesso.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Nova loja'
        context['titulo_bloco'] = 'Cadastrar loja e gestor'
        return context


class LojaUpdateView(MasterAdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Loja
    form_class = LojaForm
    template_name = 'lojas/loja_edit.html'
    success_url = reverse_lazy('lojas:loja_list')
    success_message = 'Loja atualizada com sucesso.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Editar loja'
        context['titulo_bloco'] = 'Editar dados da loja'
        return context


class LojaDeleteView(MasterAdminRequiredMixin, DeleteView):
    model = Loja
    template_name = 'lojas/loja_confirm_delete.html'
    success_url = reverse_lazy('lojas:loja_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Excluir loja'
        return context


class MinhaLojaUpdateView(StoreManagerRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Loja
    form_class = LojaForm
    template_name = 'lojas/minha_loja_form.html'
    success_url = reverse_lazy('lojas:minha_loja')
    success_message = 'Dados da loja atualizados com sucesso.'

    def get_object(self, queryset=None):
        return get_user_store(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Minha loja'
        context['titulo_bloco'] = 'Personalizar loja'
        return context
