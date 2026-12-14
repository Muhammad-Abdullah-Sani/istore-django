from django.conf import settings
from django.db import models
from catalog.models import Product
class CartItem(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='cart_items')
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity=models.PositiveIntegerField(default=1)
    class Meta: constraints=[models.UniqueConstraint(fields=['user','product'],name='unique_cart_user_product')]
    def __str__(self): return f'{self.user} - {self.product} x {self.quantity}'
    @property
    def subtotal(self): return self.product.price*self.quantity
class Wishlist(models.Model):
    PRIORITIES=[('Low','Low'),('Medium','Medium'),('High','High')]
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='wishlist_items')
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    description=models.TextField(blank=True); reason=models.CharField(max_length=255,blank=True); priority=models.CharField(max_length=20,choices=PRIORITIES,default='Medium'); notes=models.TextField(blank=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['user','product'],name='unique_wishlist_user_product')]
    def __str__(self): return f'{self.user} - {self.product}'
