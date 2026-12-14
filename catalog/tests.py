from django.test import TestCase
from django.urls import reverse
from .models import Product
class CatalogSmokeTests(TestCase):
    def test_home_page_loads(self):
        response=self.client.get(reverse('catalog:dashboard'))
        self.assertEqual(response.status_code,200)
    def test_category_page_loads(self):
        response=self.client.get(reverse('catalog:products',args=['iphone']))
        self.assertEqual(response.status_code,200)
    def test_product_detail_loads(self):
        product=Product.objects.create(category='iphone',series='iPhone 16',name='iPhone 16',price=1000,stock=2)
        response=self.client.get(reverse('catalog:detail',args=[product.pk]))
        self.assertEqual(response.status_code,200)
