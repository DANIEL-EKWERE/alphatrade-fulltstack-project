from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('broker', '0021_withdraw_bank_transfer'),
    ]

    operations = [
        migrations.AddField(
            model_name='deposit',
            name='method',
            field=models.CharField(choices=[('CRYPTO', 'Crypto'), ('BANK', 'Bank transfer')], default='CRYPTO', max_length=10),
        ),
        migrations.AddField(
            model_name='deposit',
            name='bank_name',
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name='deposit',
            name='sender_name',
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name='deposit',
            name='account_number',
            field=models.CharField(blank=True, max_length=34),
        ),
    ]
