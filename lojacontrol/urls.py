from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from .auth_views import LojaLoginView, LojaLogoutView

admin.site.site_header = 'LojaControl Admin'
admin.site.site_title = 'LojaControl'
admin.site.index_title = 'Gerenciamento da loja'

urlpatterns = [
    path('entrar/', LojaLoginView.as_view(), name='login'),
    path('sair/', LojaLogoutView.as_view(), name='logout'),
    path('admin/', admin.site.urls),
    path('funcionarios/', include('funcionarios.urls')),
    path('lojas/', include('lojas.urls')),
    path('', include('dashboard.urls')),
    path('caixa/', include('caixa.urls')),
    path('produtos/', include('produtos.urls')),
    path('clientes/', include('clientes.urls')),
    path('vendas/', include('vendas.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
