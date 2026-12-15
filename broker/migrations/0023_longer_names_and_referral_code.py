from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('broker', '0022_deposit_bank_transfer'),
    ]

    operations = [
        migrations.AlterField(
            model_name='account',
            name='first_name',
            field=models.CharField(default='', max_length=150),
        ),
        migrations.AlterField(
            model_name='account',
            name='last_name',
            field=models.CharField(default='', max_length=150),
        ),
        migrations.AlterField(
            model_name='dashboard',
            name='referral_code',
            field=models.CharField(default=0, max_length=50),
        ),
    ]
