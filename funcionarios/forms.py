from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from lojacontrol.roles import grant_sales_employee_role

User = get_user_model()


class FuncionarioCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password1', 'password2']
        labels = {
            'first_name': 'Nome',
            'last_name': 'Sobrenome',
            'username': 'Usuário',
            'email': 'E-mail',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome do funcionário'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Sobrenome'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'usuario.vendas'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'funcionario@loja.com'}),
        }

    password1 = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Senha de acesso'}),
    )
    password2 = forms.CharField(
        label='Confirmar senha',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repita a senha'}),
    )

    def __init__(self, *args, loja=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.loja = loja

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = False
        user.is_superuser = False
        user.is_active = True
        if commit:
            user.save()
            grant_sales_employee_role(user, self.loja)
        return user
