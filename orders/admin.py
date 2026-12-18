from django.contrib import admin
from orders.models import Order,OrderedItem
# Register your models here.

class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'owner',
        'total_price',
        'order_status',
        'created_at'       
     ]
    list_filter = ('order_status',
                    'created_at',
                    'owner'
                    )
    search_fields = ('owner__user__username',)

admin.site.register(Order, OrderAdmin)