from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('broker', '0023_longer_names_and_referral_code'),
    ]

    operations = [
        migrations.AddField(
            model_name='account',
            name='iban',
            field=models.CharField(blank=True, default='', max_length=34),
        ),
        migrations.AddField(
            model_name='account',
            name='base_currency',
            field=models.CharField(choices=[('USD', 'US Dollar'), ('EUR', 'Euro'), ('GBP', 'British Pound'), ('NGN', 'Nigerian Naira'), ('CAD', 'Canadian Dollar'), ('AUD', 'Australian Dollar'), ('JPY', 'Japanese Yen'), ('CHF', 'Swiss Franc'), ('ZAR', 'South African Rand'), ('KES', 'Kenyan Shilling')], default='USD', max_length=3),
        ),
    ]
