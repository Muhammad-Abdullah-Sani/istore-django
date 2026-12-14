from django.contrib import admin
from .models import Product,Review
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin): list_display=('name','category','price','stock','status'); list_filter=('category','status'); search_fields=('name','series')
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin): list_display=('product','user','rating','created_at'); list_filter=('rating',)
