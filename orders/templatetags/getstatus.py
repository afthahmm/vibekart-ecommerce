from django import template

register = template.Library()

@register.simple_tag(name='getstatus')
def getstatus(status_code):

    status_array = {
        1: 'Order Confirmed',
        2: 'Order Processed',
        3: 'Order Delivered',
        4: 'Order Rejected'
    }

    return status_array.get(status_code, 'Unknown')