from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from lojacontrol.roles import assign_store_manager_role

from .models import Loja

User = get_user_model()


COLOR_INPUT_ATTRS = {'class': 'form-control', 'type': 'color'}


class LojaForm(forms.ModelForm):
    class Meta:
        model = Loja
        fields = [
            'nome',
            'logo',
            'cor_primaria',
            'cor_secundaria',
            'cor_fundo',
            'cor_painel',
            'cor_texto',
            'cor_menu',
            'cor_texto_menu',
            'ativa',
        ]
        labels = {
            'nome': 'Nome da loja',
            'logo': 'Logo da loja',
            'cor_primaria': 'Cor primária',
            'cor_secundaria': 'Cor secundária',
            'cor_fundo': 'Cor de fundo',
            'cor_painel': 'Cor dos painéis',
            'cor_texto': 'Cor do texto',
            'cor_menu': 'Cor do menu lateral',
            'cor_texto_menu': 'Texto do menu lateral',
            'ativa': 'Loja ativa',
        }
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome da sua loja'}),
            'logo': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'cor_primaria': forms.TextInput(attrs=COLOR_INPUT_ATTRS),
            'cor_secundaria': forms.TextInput(attrs=COLOR_INPUT_ATTRS),
            'cor_fundo': forms.TextInput(attrs=COLOR_INPUT_ATTRS),
            'cor_painel': forms.TextInput(attrs=COLOR_INPUT_ATTRS),
            'cor_texto': forms.TextInput(attrs=COLOR_INPUT_ATTRS),
            'cor_menu': forms.TextInput(attrs=COLOR_INPUT_ATTRS),
            'cor_texto_menu': forms.TextInput(attrs=COLOR_INPUT_ATTRS),
            'ativa': forms.CheckboxInput(attrs={'class': 'checkbox-input'}),
        }


class LojaManagerCreateForm(UserCreationForm):
    nome_loja = forms.CharField(
        label='Nome da loja',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome da loja'}),
    )
    logo = forms.ImageField(
        label='Logo da loja',
        required=False,
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
    )
    cor_primaria = forms.CharField(
        label='Cor primária',
        initial='#1f5eff',
        widget=forms.TextInput(attrs=COLOR_INPUT_ATTRS),
    )
    cor_secundaria = forms.CharField(
        label='Cor secundária',
        initial='#f08b44',
        widget=forms.TextInput(attrs=COLOR_INPUT_ATTRS),
    )
    cor_fundo = forms.CharField(
        label='Cor de fundo',
        initial='#f4efe8',
        widget=forms.TextInput(attrs=COLOR_INPUT_ATTRS),
    )
    cor_painel = forms.CharField(
        label='Cor dos painéis',
        initial='#fffaf4',
        widget=forms.TextInput(attrs=COLOR_INPUT_ATTRS),
    )
    cor_texto = forms.CharField(
        label='Cor do texto',
        initial='#261c15',
        widget=forms.TextInput(attrs=COLOR_INPUT_ATTRS),
    )
    cor_menu = forms.CharField(
        label='Cor do menu lateral',
        initial='#2a211b',
        widget=forms.TextInput(attrs=COLOR_INPUT_ATTRS),
    )
    cor_texto_menu = forms.CharField(
        label='Texto do menu lateral',
        initial='#fff4eb',
        widget=forms.TextInput(attrs=COLOR_INPUT_ATTRS),
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password1', 'password2']
        labels = {
            'first_name': 'Nome',
            'last_name': 'Sobrenome',
            'username': 'Usuário gestor',
            'email': 'E-mail',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome do gestor'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Sobrenome'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'gestor.loja'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'gestor@loja.com'}),
        }

    password1 = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Senha inicial'}),
    )
    password2 = forms.CharField(
        label='Confirmar senha',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repita a senha'}),
    )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = False
        user.is_superuser = False
        user.is_active = True
        if commit:
            user.save()
            loja = Loja.objects.create(
                nome=self.cleaned_data['nome_loja'],
                logo=self.cleaned_data.get('logo'),
                cor_primaria=self.cleaned_data['cor_primaria'],
                cor_secundaria=self.cleaned_data['cor_secundaria'],
                cor_fundo=self.cleaned_data['cor_fundo'],
                cor_painel=self.cleaned_data['cor_painel'],
                cor_texto=self.cleaned_data['cor_texto'],
                cor_menu=self.cleaned_data['cor_menu'],
                cor_texto_menu=self.cleaned_data['cor_texto_menu'],
            )
            assign_store_manager_role(user, loja)
        return user
