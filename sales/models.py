from django.conf import settings
from django.db import models
from catalog.models import Product
class Order(models.Model):
    STATUSES=[('pending','Pending'),('confirmed','Confirmed'),('shipped','Shipped'),('delivered','Delivered'),('cancelled','Cancelled')]
    PAYMENTS=[('jazzcash','JazzCash'),('easypaisa','Easypaisa'),('bank_transfer','Bank Transfer')]
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='orders')
    total=models.PositiveIntegerField(default=0); status=models.CharField(max_length=20,choices=STATUSES,default='pending'); created_at=models.DateTimeField(auto_now_add=True)
    full_name=models.CharField(max_length=100); phone=models.CharField(max_length=20); address=models.CharField(max_length=255); city=models.CharField(max_length=80); cnic=models.CharField(max_length=15)
    payment_method=models.CharField(max_length=20,choices=PAYMENTS); transaction_id=models.CharField(max_length=60)
    def __str__(self): return f'Order #{self.pk} - {self.user}'
class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='items'); product=models.ForeignKey(Product,on_delete=models.PROTECT); quantity=models.PositiveIntegerField(default=1); price=models.PositiveIntegerField()
    @property
    def subtotal(self): return self.quantity*self.price
    def __str__(self): return f'{self.product} x {self.quantity}'
