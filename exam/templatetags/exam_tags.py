# exam/templatetags/exam_tags.py
from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Return value from dictionary using key"""
    return dictionary.get(str(key))  # ensure key is string
