from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import CustomUser, Vendor
from store.models import Brand, Category, Product, ProductVariant

from .models import Banner


class HomepageTests(TestCase):
    def setUp(self):
        self.url = reverse('core:index')

    def make_laptop(self):
        owner = CustomUser.objects.create_user('seller', email='seller@example.com')
        return Product.objects.create(
            vendor=Vendor.objects.create(user=owner, store_name='Test shop'),
            category=Category.objects.create(name='Laptops'),
            brand=Brand.objects.create(name='Apple'),
            title='MacBook Pro 16 M2 Pro', price=1000000,
        )

    def test_empty_store_offers_contact_and_no_purchase(self):
        page = self.client.get(self.url)
        self.assertContains(page, 'data-department="Laptops"')
        self.assertContains(page, reverse('core:contact'))
        self.assertNotContains(page, reverse('orders:cart_add'))

    def test_only_scheduled_active_banners_are_shown(self):
        now = timezone.now()
        for title, active, end in [('Live promotion', True, 1), ('Hidden promotion', False, 1),
                                   ('Past promotion', True, -1)]:
            Banner.objects.create(
                title=title, is_active=active, image='banners/test.jpg',
                start_date=now - timedelta(days=2), end_date=now + timedelta(days=end),
                target_url='https://example.com/',
            )
        page = self.client.get(self.url)
        self.assertContains(page, 'Live promotion')
        self.assertNotContains(page, 'Hidden promotion')
        self.assertNotContains(page, 'Past promotion')

    def test_single_purchasable_variant_drives_price_and_cart(self):
        product = self.make_laptop()
        ProductVariant.objects.create(product=product, sku='empty', stock=0)
        ProductVariant.objects.create(product=product, sku='disabled', is_active=False, stock=5)
        page = self.client.get(self.url)
        self.assertContains(page, 'Out of stock')
        self.assertNotContains(page, reverse('orders:cart_add'))
        option = ProductVariant.objects.create(
            product=product, sku='standard', stock=1, additional_price=100,
        )
        page = self.client.get(self.url)
        self.assertContains(page, reverse('store:filter') + '?category=laptops')
        self.assertContains(page, '₦1,000,100')
        self.assertContains(page, f'name="variant_id" value="{option.pk}"')
        self.assertContains(page, reverse('orders:cart_add'))
        drawer = self.client.post(
            reverse('orders:cart_add'), {'variant_id': option.pk, 'quantity': 1},
            HTTP_HX_REQUEST='true',
        )
        self.assertContains(drawer, product.title)

    def test_multiple_options_link_to_details_instead_of_picking_a_variant(self):
        product = self.make_laptop()
        for sku in ('standard', 'pro'):
            ProductVariant.objects.create(product=product, sku=sku, stock=2)
        self.client.force_login(product.vendor.user)
        page = self.client.get(self.url)
        self.assertContains(page, reverse('accounts:overview'))
        self.assertContains(page, reverse('store:product_detail', args=[product.slug]))
        self.assertContains(page, 'Choose options')
        self.assertNotContains(page, reverse('orders:cart_add'))

    def test_signed_in_customer_can_save_a_product(self):
        product = self.make_laptop()
        self.client.force_login(product.vendor.user)
        url = reverse('store:wishlist_toggle', args=[product.pk])
        self.assertContains(self.client.get(self.url), f'hx-post="{url}"')
        self.client.post(url, HTTP_HX_REQUEST='true')
        self.assertContains(self.client.get(self.url), 'aria-pressed="true"')
