from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from broker.countries import COUNTRIES, CURRENCIES

# Create your models here.

class Dashboard(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    deposit_wallet_balance = models.IntegerField(default=0.0)
    interest_wallet_balance = models.IntegerField(default=0.0)
    total_invest_balance = models.IntegerField(default=0.0)
    total_deposit = models.IntegerField(default=0.0)
    total_withdraw = models.IntegerField(default=0.0)
    referral_balance = models.IntegerField(default=0.0)
    referral_code = models.CharField(default=0,max_length=50)
    ai_trading_enabled = models.BooleanField(default=False)
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.user.username

class Histotry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.CharField(max_length=50)
    date = models.DateField(auto_now_add=True)
    tType = models.CharField(default="N/A", max_length=50)
    wallet_Address = models.CharField(default="N/A", max_length=100)
    status = models.CharField(max_length=50,choices=[('PENDING','PENDING'),('DECLINED','DECLINED'),('APPROVED','APPROVED')],default='PENDING')

    def __str__(self):
        return self.user.username
    

class Deposit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.CharField(max_length=50)
    method = models.CharField(default="CRYPTO", max_length=10, choices=[('CRYPTO','Crypto'),('BANK','Bank transfer')])
    wallet_Address = models.CharField(max_length=100,blank=True, null=True)
    bank_name = models.CharField(max_length=100, blank=True)
    sender_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=34, blank=True)
    status = models.CharField(default="PENDING", max_length=50,choices=[('PENDING','PENDING'),('DECLINED','DECLINED'),('APPROVED','APPROVED')])
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


class Withdraw(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.CharField(max_length=50)
    method = models.CharField(default="CRYPTO", max_length=10, choices=[('CRYPTO','Crypto'),('BANK','Bank transfer')])
    wallet_Address = models.CharField(max_length=100, blank=True)
    bank_name = models.CharField(max_length=100, blank=True)
    recipient_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=34, blank=True)
    status = models.CharField(default="PENDING", max_length=50,choices=[('PENDING','PENDING'),('DECLINED','DECLINED'),('APPROVED','APPROVED')])
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


class Account(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=150, default='')
    last_name = models.CharField(max_length=150, default='')
    referral = models.CharField(max_length=50,null=False,blank=False)
    phone = models.CharField(max_length=50)
    iban = models.CharField(max_length=34, blank=True, default='')
    base_currency = models.CharField(max_length=3, choices=CURRENCIES, default='USD')
    address = models.CharField(max_length=50, default='N/A',blank=True,null=True)
    state = models.CharField(max_length=50, default='N/A',blank=True,null=True)
    city = models.CharField(max_length=50, default='N/A',blank=True,null=True)
    zipcode = models.CharField(max_length=50, default='N/A',blank=True,null=True)
    country = models.CharField(max_length=50,choices=COUNTRIES)

    def __str__(self):
        return self.user.first_name


class Investment(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    capital = models.CharField(max_length=50)
    daily = models.CharField(max_length=50)
    weekly = models.CharField(max_length=50)
    monthly = models.CharField(max_length=50)

    def __str__(self):
        return self.user.username
    

class ContactUs(models.Model):
    full_name = models.CharField(max_length=50)
    email = models.EmailField(max_length=254)
    message = models.TextField()

    def __str__(self):
        return self.full_name
    
class Subscribe(models.Model):
    email = models.EmailField(max_length=254)

    def __str__(self):
        return self.email


@receiver(post_save, sender=User)
def create_dashboard_for_user(sender, instance, created, **kwargs):
    if created:
        Dashboard.objects.get_or_create(
            user=instance,
            defaults={
                'deposit_wallet_balance': 0,
                'interest_wallet_balance': 0,
                'total_invest_balance': 0,
                'total_deposit': 0,
                'total_withdraw': 0,
                'referral_balance': 0,
                'referral_code': '',
            },
        )
