from django.contrib.auth import logout
from django.contrib.auth.views import LoginView, LogoutView
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy

from .roles import is_master_admin, is_sales_employee


class LojaLoginView(LoginView):
    template_name = 'registration/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        if is_master_admin(self.request.user):
            return reverse_lazy('lojas:loja_list')
        if is_sales_employee(self.request.user):
            return reverse_lazy('vendas:venda_create')
        return reverse_lazy('dashboard:home')


class LojaLogoutView(LogoutView):
    http_method_names = ['get', 'post', 'options']
    next_page = reverse_lazy('login')

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            logout(request)
        return HttpResponseRedirect(self.get_success_url())
