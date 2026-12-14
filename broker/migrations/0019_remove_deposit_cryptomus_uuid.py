from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('broker', '0018_dashboard_ai_trading_enabled'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='deposit',
            name='cryptomus_uuid',
        ),
    ]
