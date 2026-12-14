from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('broker', '0017_subscribe'),
    ]

    operations = [
        migrations.AddField(
            model_name='dashboard',
            name='ai_trading_enabled',
            field=models.BooleanField(default=False),
        ),
    ]
