from django.urls import path
from . import views
app_name='catalog'
urlpatterns=[path('',views.dashboard,name='dashboard'),path('category/<str:category>/',views.product_list,name='products'),path('product/<int:pk>/',views.product_detail,name='detail'),path('manage/',views.admin_dashboard,name='admin'),path('manage/product/save/',views.admin_product_save,name='product_save'),path('manage/product/<int:pk>/delete/',views.admin_product_delete,name='product_delete'),path('manage/user/<int:pk>/delete/',views.admin_user_delete,name='user_delete')]
