from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect

from .roles import get_user_store, is_master_admin, is_sales_employee, is_store_manager


class AuthenticatedAccessMixin(LoginRequiredMixin):
    login_url = 'login'


class MasterAdminRequiredMixin(AuthenticatedAccessMixin):
    def dispatch(self, request, *args, **kwargs):
        if not is_master_admin(request.user):
            messages.warning(request, 'Apenas o superusuário principal pode acessar esta área.')
            return redirect('login')
        return super().dispatch(request, *args, **kwargs)


class StoreManagerRequiredMixin(AuthenticatedAccessMixin):
    def dispatch(self, request, *args, **kwargs):
        if is_master_admin(request.user):
            messages.info(request, 'Use o painel de lojas para cadastrar gestores e administrar as lojas.')
            return redirect('lojas:loja_list')
        if not is_store_manager(request.user) or not get_user_store(request.user):
            messages.warning(request, 'Seu perfil não possui acesso a esta área.')
            return redirect('vendas:venda_create')
        return super().dispatch(request, *args, **kwargs)


class FullAccessRequiredMixin(StoreManagerRequiredMixin):
    pass


class SalesModuleAccessMixin(AuthenticatedAccessMixin):
    def dispatch(self, request, *args, **kwargs):
        if is_master_admin(request.user):
            messages.info(request, 'O superusuário administra lojas e usuários pelo painel global.')
            return redirect('lojas:loja_list')
        if not get_user_store(request.user):
            messages.warning(request, 'Seu usuário ainda não está vinculado a uma loja.')
            return redirect('login')
        return super().dispatch(request, *args, **kwargs)


class SalesManagerOnlyMixin(SalesModuleAccessMixin):
    def dispatch(self, request, *args, **kwargs):
        if is_sales_employee(request.user):
            messages.warning(request, 'Funcionários de vendas não podem editar ou excluir vendas.')
            return redirect('vendas:venda_list')
        return super().dispatch(request, *args, **kwargs)
