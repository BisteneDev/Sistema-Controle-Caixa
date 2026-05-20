from django.conf import settings
from django.db import models


class Loja(models.Model):
    nome = models.CharField(max_length=160)
    logo = models.ImageField(upload_to='lojas/', blank=True, null=True)
    cor_primaria = models.CharField(max_length=7, default='#1f5eff')
    cor_secundaria = models.CharField(max_length=7, default='#f08b44')
    cor_fundo = models.CharField(max_length=7, default='#f4efe8')
    cor_painel = models.CharField(max_length=7, default='#fffaf4')
    cor_texto = models.CharField(max_length=7, default='#261c15')
    cor_menu = models.CharField(max_length=7, default='#2a211b')
    cor_texto_menu = models.CharField(max_length=7, default='#fff4eb')
    ativa = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nome']
        verbose_name = 'Loja'
        verbose_name_plural = 'Lojas'

    def __str__(self):
        return self.nome


class PerfilUsuario(models.Model):
    class Papel(models.TextChoices):
        GESTOR = 'gestor', 'Gestor'
        FUNCIONARIO = 'funcionario', 'Funcionário'

    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil')
    loja = models.ForeignKey(Loja, on_delete=models.SET_NULL, null=True, blank=True, related_name='usuarios')
    papel = models.CharField(max_length=20, choices=Papel.choices, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Perfil do usuário'
        verbose_name_plural = 'Perfis dos usuários'

    def __str__(self):
        return f'{self.usuario.username} - {self.get_papel_display() or "Sem papel"}'
