from lojas.models import PerfilUsuario


MASTER_ADMIN_USERNAME = 'Bistene'


def get_user_profile(user):
    if not user or not user.is_authenticated:
        return None
    perfil, _ = PerfilUsuario.objects.get_or_create(usuario=user)
    return perfil


def get_user_store(user):
    perfil = get_user_profile(user)
    return getattr(perfil, 'loja', None)


def is_master_admin(user):
    return bool(user and user.is_authenticated and user.is_superuser and user.username == MASTER_ADMIN_USERNAME)


def is_store_manager(user):
    perfil = get_user_profile(user)
    return bool(
        user
        and user.is_authenticated
        and not is_master_admin(user)
        and perfil
        and perfil.papel == PerfilUsuario.Papel.GESTOR
        and perfil.loja_id
    )


def is_sales_employee(user):
    perfil = get_user_profile(user)
    return bool(
        user
        and user.is_authenticated
        and not is_master_admin(user)
        and perfil
        and perfil.papel == PerfilUsuario.Papel.FUNCIONARIO
        and perfil.loja_id
    )


def assign_store_manager_role(user, loja):
    perfil = get_user_profile(user)
    perfil.loja = loja
    perfil.papel = PerfilUsuario.Papel.GESTOR
    perfil.save(update_fields=['loja', 'papel', 'atualizado_em'])
    return perfil


def grant_sales_employee_role(user, loja):
    perfil = get_user_profile(user)
    perfil.loja = loja
    perfil.papel = PerfilUsuario.Papel.FUNCIONARIO
    perfil.save(update_fields=['loja', 'papel', 'atualizado_em'])
    return perfil
