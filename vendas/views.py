import json

from django import forms
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import DeleteView, DetailView, ListView, View

from lojacontrol.access import SalesManagerOnlyMixin, SalesModuleAccessMixin
from lojacontrol.roles import get_user_store, is_sales_employee
from produtos.models import Produto

from .forms import ItemVendaFormSet, VendaForm
from .models import Venda


class VendaListView(SalesModuleAccessMixin, ListView):
    model = Venda
    template_name = 'vendas/venda_list.html'
    context_object_name = 'vendas'

    def get_queryset(self):
        queryset = super().get_queryset().select_related('cliente', 'vendedor').filter(loja=get_user_store(self.request.user))
        if is_sales_employee(self.request.user):
            queryset = queryset.filter(vendedor=self.request.user)

        termo = self.request.GET.get('q', '').strip()
        if termo:
            filtros = (
                Q(cliente__nome__icontains=termo)
                | Q(vendedor__username__icontains=termo)
                | Q(vendedor__first_name__icontains=termo)
                | Q(vendedor__last_name__icontains=termo)
            )
            if termo.isdigit():
                filtros |= Q(id=int(termo))
            queryset = queryset.filter(filtros)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Vendas'
        context['busca'] = self.request.GET.get('q', '')
        return context


class VendaDetailView(SalesModuleAccessMixin, DetailView):
    model = Venda
    template_name = 'vendas/venda_detail.html'
    context_object_name = 'venda'

    def get_queryset(self):
        queryset = (
            super().get_queryset()
            .select_related('cliente', 'vendedor')
            .prefetch_related('itens__produto')
            .filter(loja=get_user_store(self.request.user))
        )
        if is_sales_employee(self.request.user):
            queryset = queryset.filter(vendedor=self.request.user)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = f'Venda #{self.object.pk}'
        return context


class BaseVendaFormView(SalesModuleAccessMixin, View):
    template_name = 'vendas/venda_form.html'
    success_url = reverse_lazy('vendas:venda_list')
    success_message = ''
    titulo_pagina = ''
    titulo_bloco = ''
    object = None

    def get_object(self):
        if self.object is not None:
            return self.object
        pk = self.kwargs.get('pk')
        if pk:
            queryset = Venda.objects.filter(loja=get_user_store(self.request.user))
            if is_sales_employee(self.request.user):
                queryset = queryset.filter(vendedor=self.request.user)
            self.object = get_object_or_404(queryset, pk=pk)
        return self.object

    def get_form(self, data=None, instance=None):
        form = VendaForm(data=data, instance=instance, loja=get_user_store(self.request.user))
        if is_sales_employee(self.request.user):
            form.fields['status'].widget = forms.HiddenInput()
            form.fields['status'].initial = Venda.Status.FINALIZADA
        return form

    def get_formset(self, data=None, instance=None):
        return ItemVendaFormSet(data=data, instance=instance, form_kwargs={'loja': get_user_store(self.request.user)})

    def get_context_data(self, form, formset):
        produtos = Produto.objects.filter(loja=get_user_store(self.request.user), ativo=True).order_by('nome')
        vendedor_atual = self.request.user.get_full_name() or self.request.user.username
        return {
            'form': form,
            'formset': formset,
            'titulo_pagina': self.titulo_pagina,
            'titulo_bloco': self.titulo_bloco,
            'vendedor_atual': vendedor_atual,
            'product_prices': json.dumps({str(produto.id): str(produto.preco_venda) for produto in produtos}),
        }

    def render_form(self, request, form, formset):
        return render(request, self.template_name, self.get_context_data(form, formset))

    def save_forms(self, form, formset):
        with transaction.atomic():
            self.object = form.save(commit=False)
            if not self.object.vendedor_id:
                self.object.vendedor = self.request.user
            if not self.object.loja_id:
                self.object.loja = get_user_store(self.request.user)
            if is_sales_employee(self.request.user):
                self.object.status = Venda.Status.FINALIZADA
            self.object.save()
            formset.instance = self.object
            formset.save()
            self.object.recalcular_total()
            self.object.sincronizar_estoque()

    def get(self, request, *args, **kwargs):
        instance = self.get_object()
        form = self.get_form(instance=instance)
        formset = self.get_formset(instance=instance)
        return self.render_form(request, form, formset)

    def post(self, request, *args, **kwargs):
        instance = self.get_object()
        form = self.get_form(data=request.POST, instance=instance)
        formset = self.get_formset(data=request.POST, instance=instance)
        if form.is_valid() and formset.is_valid():
            try:
                self.save_forms(form, formset)
            except ValidationError as exc:
                form.add_error(None, exc)
            else:
                messages.success(request, self.success_message)
                return redirect(self.success_url)
        return self.render_form(request, form, formset)


class VendaCreateView(BaseVendaFormView):
    success_message = 'Venda registrada com sucesso.'
    titulo_pagina = 'Nova venda'
    titulo_bloco = 'Registrar venda'


class VendaUpdateView(SalesManagerOnlyMixin, BaseVendaFormView):
    success_message = 'Venda atualizada com sucesso.'
    titulo_pagina = 'Editar venda'
    titulo_bloco = 'Atualizar venda'


class VendaDeleteView(SalesManagerOnlyMixin, DeleteView):
    model = Venda
    template_name = 'vendas/venda_confirm_delete.html'
    success_url = reverse_lazy('vendas:venda_list')

    def get_queryset(self):
        return Venda.objects.filter(loja=get_user_store(self.request.user))

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        self.object.delete()
        messages.success(request, 'Venda excluída com sucesso.')
        return redirect(self.success_url)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Excluir venda'
        return context
