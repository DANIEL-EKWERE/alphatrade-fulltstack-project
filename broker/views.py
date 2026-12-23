from django.core.exceptions import ObjectDoesNotExist
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import logout,login, authenticate
from broker.models import Account, Dashboard, Histotry, Withdraw,Deposit, Investment,ContactUs, Subscribe
from django.contrib import messages
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError
from django.db import transaction as db_transaction  # the view below is also called "transaction"
from broker.countries import COUNTRIES, CURRENCIES
from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
# Create your views here.


def index(request):
    user = request.user
    if user.is_authenticated:
        return redirect('/dashboard/')
    return render(request, 'index.html')

# from django.contrib.auth.decorators import login_required
# from django.shortcuts import render
# from django.core.exceptions import ObjectDoesNotExist
# from your_app.models import Dashboard, History  # Replace `your_app` with the correct app name

@login_required
def dashboard(request):
    user = request.user

    # Initialize variables with default values
    details, _ = Dashboard.objects.get_or_create(
        user=user,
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
    profile, _ = Account.objects.get_or_create(
        user=user,
        defaults={
            'first_name': user.first_name,
            'last_name': user.last_name,
            'referral': '',
            'phone': '',
            'country': '',
        },
    )
    pending = None
    approved = None
    cancelled = None
    deposits = None
    withdraws = None

    try:
        # Fetch History objects based on transaction type
        # pending = Histotry.objects.filter(user=user, tType="PENDING")
        # approved = Histotry.objects.filter(user=user, tType="APPROVED")
        # cancelled = Histotry.objects.filter(user=user, tType="CANCELLED")

        deposits = Deposit.objects.filter(user=user).order_by("-date")
        withdraws = Withdraw.objects.filter(user=user).order_by("-date")
        for x in deposits:
            if x.status == "APPROVED":
                details.deposit_wallet_balance += int(x.amount)

        # withdrawals are paid out of the interest wallet
        for x in withdraws:
            if x.status == "APPROVED":
                details.interest_wallet_balance -= int(x.amount)
        
        # if withdraws.amount == 0.0:
        #     print(0)
        # else:
        #     print("its not")
    except ObjectDoesNotExist:
        # Handle case where Dashboard or related objects do not exist
        print("No Dashboard object or related data found for the user.",user)

    # Pass all required data to the template
    return render(
        request, 
        'dashboard.html', 
        {
            'details': details,
            'pending': pending,
            'approved': approved,
            'cancelled': cancelled,
            'deposits': deposits,
            'withdraws':withdraws,
            'recent_deposits': deposits[:5] if deposits is not None else [],
            'recent_withdraws': withdraws[:5] if withdraws is not None else [],
            'profile':profile,
        }
    )


@login_required
def profile(request):
    user = request.user
    profile, _ = Account.objects.get_or_create(
        user=user,
        defaults={
            'first_name': user.first_name,
            'last_name': user.last_name,
            'phone': '',
            'country': '',
        }
    )

    if request.method == "POST":
        profile.first_name = request.POST.get('first_name', '').strip()
        profile.last_name = request.POST.get('last_name', '').strip()
        profile.iban = request.POST.get('iban', '').strip().replace(' ', '').upper()
        profile.base_currency = request.POST.get('base_currency', profile.base_currency)
        if profile.iban and not (15 <= len(profile.iban) <= 34 and profile.iban.isalnum()):
            messages.error(request, 'Enter a valid IBAN.')
            return redirect('profile')
        if profile.base_currency not in dict(CURRENCIES):
            profile.base_currency = 'USD'
        profile.address = request.POST.get('address', '').strip()
        profile.state = request.POST.get('state', '').strip()
        profile.city = request.POST.get('city', '').strip()
        profile.zipcode = request.POST.get('zipcode', '').strip()
        profile.phone = request.POST.get('phone', '').strip()
        profile.country = request.POST.get('country', profile.country)
        profile.save()

        user.first_name = profile.first_name
        user.last_name = profile.last_name
        user.save(update_fields=['first_name', 'last_name'])
        messages.success(request, 'Your profile has been updated.')
        return redirect('profile')

    return render(
        request,
        'profile.html',
        {
            'profile': profile,
            'country_choices': COUNTRIES,
            'currency_choices': CURRENCIES,
        }
    )

@login_required
def withdraw(request):
    profile = Account.objects.filter(user=request.user).first()
    return render(request, 'withdraw.html', {
        'currency': profile.base_currency if profile else 'USD',
    })

def available_balance(user):
    """Interest wallet as shown on the dashboard, minus withdrawals still pending.

    Withdrawals come out of the interest wallet; deposits stay in the deposit wallet.
    """
    try:
        balance = int(Dashboard.objects.get(user=user).interest_wallet_balance)
    except ObjectDoesNotExist:
        return 0
    for w in Withdraw.objects.filter(user=user).exclude(status="DECLINED"):
        balance -= int(w.amount)
    return max(balance, 0)


def parse_amount(raw, errors):
    """Whole-dollar amount greater than zero, or None with an error added."""
    raw = (raw or "").strip().lstrip("$").replace(",", "")
    if not raw.isdigit() or int(raw) <= 0:
        errors.append("Enter the amount as a whole number of dollars, for example 250.")
        return None
    return int(raw)


@login_required
def withdrawcrypto(request):
    user = request.user
    errors = []
    if request.method == "POST":
            address = request.POST.get('copy')
            amount = parse_amount(request.POST.get('amount'), errors)
            if amount is not None and amount > available_balance(user):
                errors.append("Your interest wallet balance is not enough for this withdrawal.")
            if errors:
                return render(request, 'withdraw-crypto.html',{'errors':errors, 'available': available_balance(user)})
            withdraw = Withdraw.objects.create(
                user=user,
                amount=amount,
                wallet_Address=address
            )

            history = Histotry.objects.create(
                user=user,
                amount=amount,
                wallet_Address=address,
                tType="Withdraw"
            )
            return redirect('/dashboard/')

    return render(request, 'withdraw-crypto.html', {'available': available_balance(user)})

@login_required
def depositbank(request):
    user = request.user
    errors = []
    form = {}
    company = settings.DEPOSIT_BANK
    configured = all(company.values())
    if request.method == "POST" and configured:
        form = {k: request.POST.get(k, '').strip() for k in ('bank_name', 'sender_name', 'account_number', 'amount')}
        account_number = form['account_number'].replace(' ', '').upper()
        if not form['bank_name']:
            errors.append("Enter the name of the bank you sent the money from.")
        if not form['sender_name']:
            errors.append("Enter the name on the account you sent the money from.")
        if not (account_number.isalnum() and 6 <= len(account_number) <= 34):
            errors.append("Enter a valid account number (6 to 34 letters or digits).")
        amount = parse_amount(form['amount'], errors)

        if not errors:
            Deposit.objects.create(
                user=user,
                amount=amount,
                method="BANK",
                bank_name=form['bank_name'],
                sender_name=form['sender_name'],
                account_number=account_number,
            )
            Histotry.objects.create(
                user=user,
                amount=amount,
                wallet_Address=f"{form['bank_name']} ****{account_number[-4:]}",
                tType="Deposit"
            )
            messages.success(request, "Your bank deposit has been submitted. It will show as approved once we receive the transfer.")
            return redirect('/dashboard/')

    return render(request, 'deposit-bank.html', {'errors': errors, 'form': form, 'company': company, 'configured': configured})

@login_required
def withdrawbank(request):
    user = request.user
    errors = []
    form = {}
    profile = Account.objects.filter(user=user).first()
    base_currency = profile.base_currency if profile else 'USD'
    if request.method == "POST":
        form = {k: request.POST.get(k, '').strip() for k in ('bank_name', 'recipient_name', 'account_number', 'amount')}
        account_number = form['account_number'].replace(' ', '').upper()
        if not form['bank_name']:
            errors.append("Enter the bank name.")
        if not form['recipient_name']:
            errors.append("Enter the recipient's name as it appears on the account.")
        if not (account_number.isalnum() and 6 <= len(account_number) <= 34):
            errors.append("Enter a valid account number (6 to 34 letters or digits).")
        amount = parse_amount(form['amount'], errors)
        if amount is not None and amount > available_balance(user):
            errors.append("Your interest wallet balance is not enough for this withdrawal.")

        if not errors:
            Withdraw.objects.create(
                user=user,
                amount=amount,
                method="BANK",
                bank_name=form['bank_name'],
                recipient_name=form['recipient_name'],
                account_number=account_number,
            )
            Histotry.objects.create(
                user=user,
                amount=amount,
                wallet_Address=f"{form['bank_name']} ****{account_number[-4:]}",
                tType="Withdraw"
            )
            messages.success(request, "Your bank withdrawal request has been submitted.")
            return redirect('/dashboard/')

    if not form and profile:
        form = {'account_number': profile.iban}
    return render(
        request,
        'withdraw-bank.html',
        {
            'errors': errors,
            'form': form,
            'available': available_balance(user),
            'currency': base_currency,
        }
    )

@login_required
def deposit(request):
    return render(request, 'deposit.html')

@login_required
def depositcrypto(request):
    user = request.user
    if request.method == "POST":
        amount = request.POST.get('amount')
        address = request.POST.get('copy')

        deposit = Deposit.objects.create(
            user=user,
            amount=amount,
            wallet_Address=address
        )

        history = Histotry.objects.create(
            user=user,
            amount=amount,
            wallet_Address=address,
            tType="Deposit"
        )


        return redirect('/dashboard/')


    return render(request, 'deposit-crypto.html')

def signup(request):
    if request.method == 'POST':
        # Get form data
        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('firstName', '').strip()
        last_name = request.POST.get('lastName', '').strip()
        password = request.POST.get('password')
        confirm_password = request.POST.get('ConfirmPassword')
        email = request.POST.get('email', '').strip()
        country = request.POST.get('country')
        phone = request.POST.get('phone', '').strip()
        referrer = request.POST.get('referrer', '').strip()
        iban = request.POST.get('iban', '').strip().replace(' ', '').upper()
        base_currency = request.POST.get('baseCurrency', 'USD')

        address = request.POST.get('address', '').strip()
        state = request.POST.get('state', '').strip()
        city = request.POST.get('city', '').strip()
        zipcode = request.POST.get('zipCode', '').strip()
       
        # Debug: Log all inputs
        print("Form Data:", username, first_name, last_name, email, phone, country, address, state, city,zipcode)

        # Validate input
        errors = []
        if password != confirm_password:
            errors.append("Passwords do not match.")
        try:
            UnicodeUsernameValidator()(username)
        except ValidationError:
            errors.append("Username can only contain letters, numbers and @ . + - _ (no spaces).")
        if not first_name:
            errors.append("Enter your first name.")
        if country not in dict(COUNTRIES):
            errors.append("Select your country.")
        if base_currency not in dict(CURRENCIES):
            errors.append("Select your base currency.")
        if iban and not (15 <= len(iban) <= 34 and iban.isalnum()):
            errors.append("Enter a valid IBAN.")
        # Postgres rejects values longer than the column, which would crash the sign-up
        too_long = (
            ("Username", username, User, 'username'),
            ("First name", first_name, Account, 'first_name'),
            ("Last name", last_name, Account, 'last_name'),
            ("Email", email, User, 'email'),
            ("Phone number", phone, Account, 'phone'),
            ("Referral code", referrer, Dashboard, 'referral_code'),
            ("Address", address, Account, 'address'),
            ("State", state, Account, 'state'),
            ("City", city, Account, 'city'),
            ("Zip code", zipcode, Account, 'zipcode'),
        )
        for label, value, model, field in too_long:
            limit = model._meta.get_field(field).max_length
            if len(value) > limit:
                errors.append(f"{label} is too long (maximum {limit} characters).")
        if User.objects.filter(username=username).exists():
            errors.append("Username already exists.")
        if User.objects.filter(email=email).exists():
            errors.append("Email already exists.")
        if Account.objects.filter(phone=phone).exists():
            errors.append("Phone number already exists.")

         # Debug: Log errors
        print("Errors:", errors)

        if errors:
            # Return errors to the template
            return render(request, 'signup.html', {
                'errors': errors,
                'countries': COUNTRIES,
                'currencies': CURRENCIES,
            })

        # Create user, account and dashboard together: if one fails, none are saved
        with db_transaction.atomic():
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            Account.objects.create(
                first_name = first_name,
                last_name=last_name,
                user=user,
                country=country,
                phone=phone,
                iban=iban,
                base_currency=base_currency,
                referral=referrer,
                address=address,
                city=city,
                state=state,
                zipcode=zipcode
            )
            Dashboard.objects.update_or_create(
                user=user,
                defaults={
                    'deposit_wallet_balance': 10.0,
                    'interest_wallet_balance': 0.0,
                    'total_invest_balance': 0.0,
                    'total_deposit': 0.0,
                    'total_withdraw': 0.0,
                    'referral_balance': 0.0,
                    'referral_code': referrer,
                },
            )
        # Deposit.objects.create(user=user,amount=0.0,wallet_Address="N/A",status="PENDING")
        # Withdraw.objects.create(user=user,amount=0.0,wallet_Address="N/A",status="PENDING")


        login(request, user)
        return redirect('/dashboard/')

    # Render the signup form
    return render(request, 'signup.html', {'countries': COUNTRIES, 'currencies': CURRENCIES})

def signin(request):

    if request.method == 'POST':
        # Get form data
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request,username=username,password=password)
        if user is not None:
            login(request,user=user)
            messages.success(request,"login successful")
            return render(request, 'dashboard.html')
    messages.error(request,"login not successful, check details and try again.")
    return render(request, 'signin.html')

def resetpassword(request):
    return render(request, 'reset-password.html')


def plans(request):
    return render(request, 'plans.html')

def privacyPolicy(request):
    return render(request, 'privacy-policy.html')

def licensing(request):
    return render(request, 'licensing.html')

def subscribe(request):
    if request.method == "POST":
        email = request.POST.get('newsletter')
        Subscribe.objects.create(email=email)
        return redirect("/")
    return redirect(request.path)

def contactus(request):
    if request.method == "POST":
        fullName = request.POST.get("fullName")
        email = request.POST.get("email")
        message = request.POST.get("Message")

        ContactUs.objects.create(
            full_name=fullName,
            email=email,
            message=message
        )
        return redirect("/")

    return render(request, 'contact.html')

def about(request):
    return render(request, 'aboutus.html')

# def signup(request):

#     return render(request, 'signup.html')

@login_required
def transaction(request):
    user = request.user
    deposits = None
    withdraws = None
    try:
        history = Histotry.objects.filter(user=user)
        deposits = Deposit.objects.filter(user=user).order_by("-date")
        withdraws = Withdraw.objects.filter(user=user)
    except ObjectDoesNotExist:
        history = None

    return render(request, 'transaction.html',{'history':history,'deposits':deposits,'withdraws':withdraws})

@login_required
def investment(request):
    user = request.user
    investment = None
    try:
        investment = Investment.objects.get(user=user)
    except ObjectDoesNotExist:
        investment = None
    return render(request, 'investment.html',{'investment':investment})

@login_required
def ai_trading(request):
    user = request.user
    details, _ = Dashboard.objects.get_or_create(
        user=user,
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
    Account.objects.get_or_create(
        user=user,
        defaults={
            'first_name': user.first_name,
            'last_name': user.last_name,
            'referral': '',
            'phone': '',
            'country': '',
        },
    )

    if request.method == "POST" and details is not None:
        details.ai_trading_enabled = request.POST.get('action') == "enable"
        details.save(update_fields=['ai_trading_enabled'])
        if details.ai_trading_enabled:
            messages.success(request, "AI trading has been enabled.")
        else:
            messages.success(request, "AI trading has been disabled.")
        return redirect('ai-trading')

    return render(request, 'ai-trading.html', {'details': details})

# def recent_activity(request):
#     """Latest approved deposits/withdrawals for the activity toasts, with names shortened."""
#     since = timezone.now() - timedelta(days=7)
#     rows = []
#     for model, kind in ((Deposit, "deposited"), (Withdraw, "withdrew")):
#         for t in model.objects.filter(status="APPROVED", date__gte=since).select_related("user").order_by("-date")[:10]:
#             rows.append((t, kind))
#     rows.sort(key=lambda r: r[0].date, reverse=True)

#     activity = []
#     for t, kind in rows[:10]:
#         try:
#             account = Account.objects.get(user=t.user)
#             first, last = account.first_name, account.last_name
#         except ObjectDoesNotExist:
#             first, last = t.user.first_name, t.user.last_name
#         first = (first or "").strip() or "A user"
#         name = first[0].upper() + first[1:]   # keep names as typed (McDonald, van der Berg)
#         if last and last.strip():
#             name += f" {last.strip()[0].upper()}."
#         activity.append({"name": name, "action": kind, "amount": t.amount, "date": t.date.isoformat()})
#     return JsonResponse({"activity": activity})

import random
from datetime import datetime, timedelta
from django.http import JsonResponse

names = [
    "John Anderson", "Michael Johnson", "Sarah Williams", "David Brown",
    "Grace Thompson", "Daniel Wilson", "Emily Davis", "Samuel Okafor",
    "Olivia Martinez", "James Miller", "Chiamaka Eze", "Benjamin Taylor",
    "Sophia Clark", "Emmanuel Adeyemi", "Isabella Moore", "Nathan Scott",
    "Esther James", "Christopher Lewis", "Victoria Adams", "Alexander King"
]

activity = []

for name in names:
    kind = random.choice(["withdrawal", "deposit"])
    amount = round(random.uniform(500, 50000), 2)
    date = datetime.now() - timedelta(
        days=random.randint(0, 30),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59)
    )

    activity.append({
        "name": name,
        "action": kind,
        "amount": amount,
        "date": date.isoformat()
    })

 



def recent_activity(request):
    return JsonResponse({"activity": activity})   

def signout(request):
    logout(request)
    return redirect('home')