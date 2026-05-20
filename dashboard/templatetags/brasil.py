from decimal import Decimal, InvalidOperation

from django import template
from django.utils import timezone

register = template.Library()


def _to_decimal(value):
    if value in (None, ''):
        return Decimal('0')
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal('0')


def _format_number_br(value, decimal_places=2):
    numero = _to_decimal(value)
    formatado = f'{numero:,.{decimal_places}f}'
    return formatado.replace(',', 'X').replace('.', ',').replace('X', '.')


@register.filter
def br_currency(value):
    return f'R$ {_format_number_br(value, 2)}'


@register.filter
def br_number(value):
    return _format_number_br(value, 2)


@register.filter
def br_date(value):
    if not value:
        return ''
    if hasattr(value, 'date') and hasattr(value, 'hour'):
        value = timezone.localtime(value)
        return value.strftime('%d/%m/%Y')
    return value.strftime('%d/%m/%Y')


@register.filter
def br_datetime(value):
    if not value:
        return ''
    if hasattr(value, 'hour'):
        value = timezone.localtime(value)
    return value.strftime('%d/%m/%Y \u00e0s %H:%M')
