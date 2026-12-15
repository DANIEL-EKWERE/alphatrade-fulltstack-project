from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('broker', '0020_account_country_iso_codes'),
    ]

    operations = [
        migrations.AddField(
            model_name='withdraw',
            name='method',
            field=models.CharField(choices=[('CRYPTO', 'Crypto'), ('BANK', 'Bank transfer')], default='CRYPTO', max_length=10),
        ),
        migrations.AlterField(
            model_name='withdraw',
            name='wallet_Address',
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name='withdraw',
            name='bank_name',
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name='withdraw',
            name='recipient_name',
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name='withdraw',
            name='account_number',
            field=models.CharField(blank=True, max_length=34),
        ),
    ]
