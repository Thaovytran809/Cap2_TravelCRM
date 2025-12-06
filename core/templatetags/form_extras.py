from django import template

register = template.Library()

@register.filter
def add_class(field, css):
    """Thêm class CSS cho field trong template"""
    return field.as_widget(attrs={"class": css})
