
from django.contrib import admin
from django.utils import timezone
from .models import Product, Order, Payment


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'brand',
        'category',
        'price',
        'stock',
    )

    list_filter = (
        'category',
        'brand',
    )

    search_fields = (
        'name',
        'brand',
        'category',
    )

    ordering = ('name',)

    fields = (
        'name',
        'brand',
        'category',
        'price',
        'description',
        'image',
        'stock',
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer_name',
        'customer_email',
        'product',
        'quantity',
        'total_price',
        'order_date',
    )

    list_filter = ('order_date',)

    search_fields = (
        'customer_name',
        'customer_email',
        'product__name',
    )

    readonly_fields = ('order_date',)
    ordering = ('-order_date',)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "id", "order", "get_customer", "get_amount",
        "upi_transaction_id", "status", "submitted_at", "verified_at"
    )
    list_filter = ("status", "submitted_at")
    search_fields = (
        "upi_transaction_id",
        "order__customer_name",
        "order__customer_email",
    )
    list_editable = ("status",)
    readonly_fields = ("submitted_at", "verified_at")

    @admin.display(description="Customer")
    def get_customer(self, obj):
        return obj.order.customer_name

    @admin.display(description="Amount")
    def get_amount(self, obj):
        return obj.order.total_price

    def save_model(self, request, obj, form, change):
        if obj.status == "PAID" and obj.verified_at is None:
            obj.verified_at = timezone.now()
        elif obj.status != "PAID":
            obj.verified_at = None
        super().save_model(request, obj, form, change)
