from django.contrib import admin
from django.utils.html import format_html
from .models import Product

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'created', 'image_tag')
    search_fields = ('name',)
    readonly_fields = ('image_tag', 'created')
    fields = ('name', 'description', 'price', 'image', 'image_tag', 'created')
    list_per_page = 20

    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height:80px;"/>', obj.image.url)
        return "-"
    image_tag.short_description = 'Image'
