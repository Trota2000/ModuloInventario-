from django import template

register = template.Library()

@register.filter
def gs(value):
    try:
        valor = int(float(value))
        return f"Gs. {valor:,}".replace(",", ".")
    except:
        return value