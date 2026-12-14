from django.urls import path
from . import views
app_name='sales'
urlpatterns=[
    path('checkout/',views.checkout,name='checkout'),
    path('my/',views.my_orders,name='my_orders'),
    path('<int:pk>/',views.order_detail,name='order_detail'),
    path('<int:pk>/status/',views.admin_status,name='admin_status')
]
