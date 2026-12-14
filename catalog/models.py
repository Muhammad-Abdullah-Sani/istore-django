from django.conf import settings
from django.db import models
class Product(models.Model):
    CATEGORIES=[('iphone','iPhone'),('macbook','MacBook'),('tablets','Tablets'),('earbuds','Earbuds'),('chargers','Chargers')]
    STATUSES=[('available','Available'),('coming_soon','Coming soon')]
    category=models.CharField(max_length=20,choices=CATEGORIES)
    series=models.CharField(max_length=100)
    name=models.CharField(max_length=150)
    variant=models.CharField(max_length=150,blank=True,null=True)
    description=models.TextField(blank=True)
    image=models.URLField(max_length=1000,blank=True)
    price=models.PositiveIntegerField(default=0)
    stock=models.PositiveIntegerField(default=0)
    status=models.CharField(max_length=20,choices=STATUSES,default='available')
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['category','name']
    def __str__(self): return self.name
class Review(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='reviews')
    rating=models.PositiveSmallIntegerField()
    comment=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-created_at']
    def __str__(self): return f'{self.product} - {self.rating}/5'
