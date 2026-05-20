from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from lojacontrol.access import FullAccessRequiredMixin
from lojacontrol.roles import get_user_store

from .forms import ProdutoForm
from .models import Produto


class ProdutoListView(FullAccessRequiredMixin, ListView):
    model = Produto
    template_name = 'produtos/produto_list.html'
    context_object_name = 'produtos'

    def get_queryset(self):
        queryset = super().get_queryset().filter(loja=get_user_store(self.request.user))
        termo = self.request.GET.get('q', '').strip()
        if termo:
            queryset = queryset.filter(
                Q(nome__icontains=termo) | Q(sku__icontains=termo) | Q(categoria__icontains=termo)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Produtos'
        context['busca'] = self.request.GET.get('q', '')
        return context


class ProdutoCreateView(FullAccessRequiredMixin, SuccessMessageMixin, CreateView):
    model = Produto
    form_class = ProdutoForm
    template_name = 'produtos/produto_form.html'
    success_url = reverse_lazy('produtos:produto_list')
    success_message = 'Produto cadastrado com sucesso.'

    def form_valid(self, form):
        form.instance.loja = get_user_store(self.request.user)
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Novo produto'
        context['titulo_bloco'] = 'Cadastrar produto'
        return context


class ProdutoUpdateView(FullAccessRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Produto
    form_class = ProdutoForm
    template_name = 'produtos/produto_form.html'
    success_url = reverse_lazy('produtos:produto_list')
    success_message = 'Produto atualizado com sucesso.'

    def get_queryset(self):
        return Produto.objects.filter(loja=get_user_store(self.request.user))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Editar produto'
        context['titulo_bloco'] = 'Atualizar produto'
        return context


class ProdutoDeleteView(FullAccessRequiredMixin, DeleteView):
    model = Produto
    template_name = 'produtos/produto_confirm_delete.html'
    success_url = reverse_lazy('produtos:produto_list')

    def get_queryset(self):
        return Produto.objects.filter(loja=get_user_store(self.request.user))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Excluir produto'
        return context

# Create your views here.
