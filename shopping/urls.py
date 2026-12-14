from django.urls import path
from . import views
app_name='shopping'
urlpatterns=[
    path('cart/',views.cart,name='cart'),
    path('cart/add/<int:pk>/',views.add_cart,name='add_cart'),
    path('cart/update/<int:pk>/',views.update_cart,name='update_cart'),
    path('cart/remove/<int:pk>/',views.remove_cart,name='remove_cart'),
    path('wishlist/',views.wishlist,name='wishlist'),
    path('wishlist/add/<int:pk>/',views.add_wishlist,name='add_wishlist'),
    path('wishlist/remove/<int:pk>/',views.remove_wishlist,name='remove_wishlist'),
    path('favourite/add/<int:pk>/',views.add_favourite,name='add_favourite'),
    path('favourite/remove/<int:product_pk>/',views.favourite_remove,name='favourite_remove'),
]