from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from lojacontrol.access import FullAccessRequiredMixin
from lojacontrol.roles import get_user_store

from .forms import ClienteForm
from .models import Cliente


class ClienteListView(FullAccessRequiredMixin, ListView):
    model = Cliente
    template_name = 'clientes/cliente_list.html'
    context_object_name = 'clientes'

    def get_queryset(self):
        queryset = super().get_queryset().filter(loja=get_user_store(self.request.user))
        termo = self.request.GET.get('q', '').strip()
        if termo:
            queryset = queryset.filter(
                Q(nome__icontains=termo) | Q(telefone__icontains=termo) | Q(email__icontains=termo)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Clientes'
        context['busca'] = self.request.GET.get('q', '')
        return context


class ClienteCreateView(FullAccessRequiredMixin, SuccessMessageMixin, CreateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'clientes/cliente_form.html'
    success_url = reverse_lazy('clientes:cliente_list')
    success_message = 'Cliente cadastrado com sucesso.'

    def form_valid(self, form):
        form.instance.loja = get_user_store(self.request.user)
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Novo cliente'
        context['titulo_bloco'] = 'Cadastrar cliente'
        return context


class ClienteUpdateView(FullAccessRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'clientes/cliente_form.html'
    success_url = reverse_lazy('clientes:cliente_list')
    success_message = 'Cliente atualizado com sucesso.'

    def get_queryset(self):
        return Cliente.objects.filter(loja=get_user_store(self.request.user))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Editar cliente'
        context['titulo_bloco'] = 'Atualizar cliente'
        return context


class ClienteDeleteView(FullAccessRequiredMixin, DeleteView):
    model = Cliente
    template_name = 'clientes/cliente_confirm_delete.html'
    success_url = reverse_lazy('clientes:cliente_list')

    def get_queryset(self):
        return Cliente.objects.filter(loja=get_user_store(self.request.user))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Excluir cliente'
        return context

# Create your views here.
