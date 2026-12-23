from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('broker', '0024_account_iban_base_currency'),
    ]

    operations = [
        migrations.AlterField(
            model_name='account',
            name='base_currency',
            field=models.CharField(
                choices=[
                    ('USD', 'US Dollar'),
                    ('EUR', 'Euro'),
                    ('GBP', 'British Pound'),
                    ('HUF', 'Hungarian Forint'),
                    ('CHF', 'Swiss Franc'),
                    ('CAD', 'Canadian Dollar'),
                    ('AUD', 'Australian Dollar'),
                    ('JPY', 'Japanese Yen'),
                    ('NZD', 'New Zealand Dollar'),
                    ('PLN', 'Polish Zloty'),
                    ('SEK', 'Swedish Krona'),
                    ('NOK', 'Norwegian Krone'),
                    ('DKK', 'Danish Krone'),
                    ('CZK', 'Czech Koruna'),
                    ('CNY', 'Chinese Yuan'),
                    ('INR', 'Indian Rupee'),
                    ('NGN', 'Nigerian Naira'),
                    ('ZAR', 'South African Rand'),
                    ('KES', 'Kenyan Shilling'),
                ],
                default='USD',
                max_length=3,
            ),
        ),
    ]
