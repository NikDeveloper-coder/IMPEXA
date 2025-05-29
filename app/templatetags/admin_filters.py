# app/templatetags/admin_filters.py

from django import template

register = template.Library()

@register.filter(name='get_item')
def get_item(dictionary, key):
    """
    Custom template filter to retrieve an item from a dictionary by key.
    Usage: {{ dictionary|get_item:key }}
    """
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None # Return None or raise an error if not a dict

from django import template

register = template.Library()

@register.filter(name='get_item')
def get_item(dictionary, key):
    return dictionary.get(key)

@register.filter(name='replace_underscore_with_space')
def replace_underscore_with_space(value):
    """Replaces underscores with spaces and capitalizes each word."""
    if isinstance(value, str):
        return value.replace('_', ' ').title() # .title() capitalizes first letter of each word
    return value

