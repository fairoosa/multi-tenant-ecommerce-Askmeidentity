from django.contrib import admin
from .models import Product



# Register your models here.
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'tenant', 'sku', 'price', 'stock', 'is_active', 'assigned_to', 'created_at')
    search_fields = ('name', 'sku', 'tenant__name')
    list_filter = ('is_active', 'tenant')
    readonly_fields = ('created_at', 'updated_at')