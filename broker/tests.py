from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from broker.models import Account, Dashboard


class ProfileViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='profile-user',
            email='profile@example.com',
            password='test-password',
        )
        self.account = Account.objects.create(
            user=self.user,
            first_name='Ada',
            last_name='Lovelace',
            referral='',
            phone='+123456789',
            address='1 Example Street',
            state='London',
            city='London',
            zipcode='SW1A',
            country='GB',
        )
        self.client.login(username='profile-user', password='test-password')

    def test_profile_displays_account_values(self):
        response = self.client.get(reverse('profile'))

        self.assertContains(response, 'Ada')
        self.assertContains(response, 'Lovelace')
        self.assertContains(response, '+123456789')
        self.assertNotContains(response, 'value="Daniel"')
        self.assertNotContains(response, 'value="Ekwere"')

    def test_profile_updates_account_values(self):
        response = self.client.post(
            reverse('profile'),
            {
                'first_name': 'Grace',
                'last_name': 'Hopper',
                'address': '2 Navy Way',
                'state': 'Virginia',
                'city': 'Arlington',
                'zipcode': '22201',
                'phone': '+987654321',
                'country': 'US',
            },
        )

        self.assertRedirects(response, reverse('profile'))
        self.account.refresh_from_db()
        self.assertEqual(self.account.first_name, 'Grace')
        self.assertEqual(self.account.last_name, 'Hopper')
        self.assertEqual(self.account.address, '2 Navy Way')
        self.assertEqual(self.account.phone, '+987654321')

    def test_ai_trading_creates_missing_dashboard_and_toggles(self):
        Dashboard.objects.filter(user=self.user).delete()

        response = self.client.get(reverse('ai-trading'))
        self.assertContains(response, 'DISABLED')
        self.assertTrue(Dashboard.objects.filter(user=self.user).exists())

        response = self.client.post(
            reverse('ai-trading'),
            {'action': 'enable'},
        )
        self.assertRedirects(response, reverse('ai-trading'))
        self.assertTrue(Dashboard.objects.get(user=self.user).ai_trading_enabled)


class SignupViewTests(TestCase):
    def test_signup_displays_iban_field(self):
        response = self.client.get(reverse('signup'))

        self.assertContains(response, 'name="iban"')
        self.assertContains(response, 'placeholder="IBAN (optional)"')
        self.assertContains(response, 'HUF')
        self.assertContains(response, 'Hungarian Forint')

    def test_signup_saves_normalized_iban(self):
        response = self.client.post(
            reverse('signup'),
            {
                'username': 'iban-user',
                'firstName': 'Iban',
                'lastName': 'Tester',
                'password': 'strong-password-123',
                'ConfirmPassword': 'strong-password-123',
                'email': 'iban@example.com',
                'country': 'GB',
                'phone': '+447700900123',
                'referrer': '',
                'iban': ' gb82 west 1234 5698 7654 32 ',
                'baseCurrency': 'HUF',
                'address': '1 Example Street',
                'state': 'London',
                'city': 'London',
                'zipCode': 'SW1A',
            },
        )

        self.assertRedirects(response, '/dashboard/')
        account = Account.objects.get(user__username='iban-user')
        self.assertEqual(account.iban, 'GB82WEST12345698765432')
        self.assertEqual(account.base_currency, 'HUF')
