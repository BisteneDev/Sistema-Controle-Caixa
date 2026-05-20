from .roles import get_user_store, is_master_admin, is_sales_employee, is_store_manager


def role_flags(request):
    user = request.user
    loja_atual = get_user_store(user)
    return {
        'usuario_master_admin': is_master_admin(user),
        'usuario_funcionario_vendas': is_sales_employee(user),
        'usuario_gestor_loja': is_store_manager(user),
        'usuario_acesso_total': is_store_manager(user),
        'loja_atual': loja_atual,
    }
