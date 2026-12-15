from django.urls import path
from .views import *


urlpatterns = [
    path('', index, name='home'),
    path('privacyPolicy/', privacyPolicy, name='privacy-policy'),
    path('licensing/', licensing, name='licensing'),
    path('dashboard/', dashboard, name='dashboard'),
    path('profile/', profile, name='profile'),
    path('deposit/', deposit, name='deposit'),
    path('depositcrypto/', depositcrypto, name='deposit-crypto'),
    path('depositbank/', depositbank, name='deposit-bank'),
    path('withdraw/', withdraw, name='withdraw'),
    path('withdrawcrypto/', withdrawcrypto, name='withdraw-crypto'),
    path('withdrawbank/', withdrawbank, name='withdraw-bank'),
    path('plans/', plans, name='plans'),
    path('subscribe/', subscribe, name='subscribe'),
    path('signin/', signin, name='signin'),
    path('signup/', signup, name='signup'),
    path('resetpassword/', resetpassword, name='reset-password'),
    path('contact/', contactus, name='contact'),
    path('about/', about, name='about'),
    path('transaction/', transaction, name='transaction'),
    path('signout/', signout, name='sign-out'),
    path('investment/', investment, name='investment'),
    path('ai-trading/', ai_trading, name='ai-trading'),
    path('api/recent-activity/', recent_activity, name='recent-activity'),
    # path('', include('broker.urls')),
]