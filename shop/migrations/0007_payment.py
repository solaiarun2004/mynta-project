# Generated for QR payment tracking
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("shop", "0006_customerprofile"),
    ]

    operations = [
        migrations.CreateModel(
            name="Payment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("upi_transaction_id", models.CharField(blank=True, max_length=100)),
                ("status", models.CharField(choices=[("PENDING", "Pending verification"), ("PAID", "Paid"), ("REJECTED", "Rejected")], default="PENDING", max_length=20)),
                ("submitted_at", models.DateTimeField(auto_now_add=True)),
                ("verified_at", models.DateTimeField(blank=True, null=True)),
                ("order", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="payment", to="shop.order")),
            ],
            options={"ordering": ["-submitted_at"]},
        ),
    ]
