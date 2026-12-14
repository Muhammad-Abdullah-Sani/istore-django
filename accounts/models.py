from django.conf import settings
from django.db import models
class Profile(models.Model):
    ROLE_CHOICES=[('user','User'),('admin','Admin')]
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='profile')
    role=models.CharField(max_length=10,choices=ROLE_CHOICES,default='user')
    phone=models.CharField(max_length=20,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.user.email or self.user.username
