from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("restaurant", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="pickuporder", name="payment_method",
            field=models.CharField(choices=[("cash", "Cash on pickup"), ("upi", "UPI at restaurant (manual payment)")], default="cash", max_length=12),
        ),
        migrations.AddField(
            model_name="pickuporder", name="payment_status",
            field=models.CharField(choices=[("pending", "Payment pending"), ("paid", "Paid — verified by restaurant")], default="pending", max_length=12),
        ),
    ]
