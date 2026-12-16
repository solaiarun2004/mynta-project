from django.db import models
from django.conf import settings


# =========================
# PRODUCT MODEL
# =========================
CATEGORY_CHOICES = [
    ('Men', 'Men'),
    ('Women', 'Women'),
    ('Kids', 'Kids'),
    ('Beauty', 'Beauty'),
    ('Footwear', 'Footwear'),
    ('Accessories', 'Accessories'),
]


class Product(models.Model):
    name = models.CharField(max_length=200)
    brand = models.CharField(max_length=100)

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True
    )

    stock = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


# =========================
# ORDER MODEL
# =========================
class Order(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='orders'
    )

    customer_name = models.CharField(max_length=100)
    customer_email = models.EmailField()

    quantity = models.PositiveIntegerField(default=1)

    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    order_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer_name} - {self.product.name}"

    class Meta:
        ordering = ['-order_date']


# =========================
# CUSTOMER PROFILE MODEL
# =========================
class CustomerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    mobile = models.CharField(max_length=10)

    def __str__(self):
        return self.user.email


# =========================
# PAYMENT MODEL
# =========================
class Payment(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pending verification"),
        ("PAID", "Paid"),
        ("REJECTED", "Rejected"),
    ]

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name="payment"
    )
    upi_transaction_id = models.CharField(max_length=100, blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING"
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Payment for Order #{self.order_id} - {self.status}"

    class Meta:
        ordering = ["-submitted_at"]
