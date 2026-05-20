# LojaControl

Sistema de gestão de loja com `Django`, `SQLite`, `HTML`, `CSS` e `JavaScript`.

## Segurança e versionamento

O projeto foi preparado para subir ao GitHub sem expor dados sensíveis:

- `SECRET_KEY` não fica mais fixa no código para produção
- `DEBUG`, `ALLOWED_HOSTS` e opções de segurança usam variáveis de ambiente
- `.env`, `db.sqlite3`, `media/` e `staticfiles/` ficam fora do repositório
- existe um `.env.example` para servir de base

## Como rodar localmente

1. Crie um arquivo `.env` na raiz do projeto com base no `.env.example`
2. Ative a venv
3. Instale as dependências
4. Rode as migrações
5. Inicie o servidor

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Exemplo de `.env`

```env
DJANGO_SECRET_KEY=troque-esta-chave-por-uma-chave-segura
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DJANGO_CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000
```

## Produção

Para produção, ajuste pelo menos:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_CSRF_TRUSTED_ORIGINS`

Exemplo:

```env
DJANGO_SECRET_KEY=uma-chave-longa-e-segura
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=seudominio.com,www.seudominio.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://seudominio.com,https://www.seudominio.com
DJANGO_SECURE_SSL_REDIRECT=True
DJANGO_SESSION_COOKIE_SECURE=True
DJANGO_CSRF_COOKIE_SECURE=True
```

## Checklist antes de publicar no GitHub

- confirme que o `.env` não está versionado
- confirme que `db.sqlite3` não será enviado
- confirme que `media/` não será enviada
- rode `python manage.py check --deploy`

## Inicializar Git e subir para GitHub

Se ainda não existir repositório Git:

```powershell
git init
git branch -M main
git add .
git commit -m "chore: prepara projeto para github"
```

Depois conecte ao GitHub:

```powershell
git remote add origin https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git
git push -u origin main
```
