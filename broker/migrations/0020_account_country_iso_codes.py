from django.db import migrations, models

import broker.countries

# Old sign-up form saved lowercase values; 'uk' is 'GB' in ISO 3166-1.
LEGACY = {'uk': 'GB'}


def to_iso_codes(apps, schema_editor):
    Account = apps.get_model('broker', 'Account')
    for account in Account.objects.all():
        code = LEGACY.get(account.country, (account.country or '').upper())
        if code != account.country:
            account.country = code
            account.save(update_fields=['country'])


class Migration(migrations.Migration):

    dependencies = [
        ('broker', '0019_remove_deposit_cryptomus_uuid'),
    ]

    operations = [
        migrations.AlterField(
            model_name='account',
            name='country',
            field=models.CharField(choices=broker.countries.COUNTRIES, max_length=50),
        ),
        migrations.RunPython(to_iso_codes, migrations.RunPython.noop),
    ]
