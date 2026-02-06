# exam/templatetags/exam_extras.py

from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """
    Safely get a value from a dictionary by key.
    Used for JSONField answers: { "question_id": "A" }
    """
    if not isinstance(dictionary, dict):
        return ''
    return dictionary.get(str(key), '')


@register.filter
def get_option(question, option_letter):
    """
    Returns the option text (A/B/C/D) for a Question instance.

    Usage:
        {{ question|get_option:"A" }}
    """
    if not question or not option_letter:
        return ''

    option_letter = str(option_letter).upper()

    return {
        'A': getattr(question, 'option_a', ''),
        'B': getattr(question, 'option_b', ''),
        'C': getattr(question, 'option_c', ''),
        'D': getattr(question, 'option_d', ''),
    }.get(option_letter, '')
