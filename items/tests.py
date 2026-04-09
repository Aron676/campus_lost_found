from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import ItemPost


class RegistrationIntegrationTest(TestCase):
    """User can register and is redirected to the dashboard."""

    def test_register_new_user(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'Str0ngPass!',
            'password2': 'Str0ngPass!',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_logs_user_in(self):
        self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'Str0ngPass!',
            'password2': 'Str0ngPass!',
        })
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.wsgi_request.user.is_authenticated)


class LoginLogoutIntegrationTest(TestCase):
    """User can log in and log out."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass12345')

    def test_login_redirects_to_dashboard(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'pass12345',
        })
        self.assertRedirects(response, reverse('dashboard'))

    def test_logout_redirects(self):
        self.client.login(username='testuser', password='pass12345')
        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302)

    def test_invalid_login_stays_on_page(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)


class DashboardIntegrationTest(TestCase):
    """Dashboard displays posts and filters correctly."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass12345')
        ItemPost.objects.create(user=self.user, status='lost', title='Lost Keys',
                                location='Library', description='Key ring')
        ItemPost.objects.create(user=self.user, status='found', title='Found Wallet',
                                location='Cafeteria', description='Brown wallet')

    def test_dashboard_shows_all_posts(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Lost Keys')
        self.assertContains(response, 'Found Wallet')

    def test_dashboard_filter_lost(self):
        response = self.client.get(reverse('dashboard') + '?status=lost')
        self.assertContains(response, 'Lost Keys')
        self.assertNotContains(response, 'Found Wallet')

    def test_dashboard_filter_found(self):
        response = self.client.get(reverse('dashboard') + '?status=found')
        self.assertContains(response, 'Found Wallet')
        self.assertNotContains(response, 'Lost Keys')


class CreatePostIntegrationTest(TestCase):
    """Authenticated users can create posts; unauthenticated users are redirected."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass12345')

    def test_unauthenticated_redirected_to_login(self):
        response = self.client.get(reverse('create_post'))
        self.assertRedirects(response, reverse('login') + '?next=' + reverse('create_post'),
                             fetch_redirect_response=False)

    def test_create_lost_post(self):
        self.client.login(username='testuser', password='pass12345')
        response = self.client.post(reverse('create_post'), {
            'status': 'lost',
            'title': 'Lost Laptop',
            'location': 'Room 101',
            'description': 'Silver MacBook',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertEqual(ItemPost.objects.filter(title='Lost Laptop').count(), 1)

    def test_create_found_post(self):
        self.client.login(username='testuser', password='pass12345')
        self.client.post(reverse('create_post'), {
            'status': 'found',
            'title': 'Found Phone',
            'location': 'Gym',
            'description': 'Black iPhone',
        })
        post = ItemPost.objects.get(title='Found Phone')
        self.assertEqual(post.status, 'found')
        self.assertEqual(post.user, self.user)

    def test_created_post_appears_on_dashboard(self):
        self.client.login(username='testuser', password='pass12345')
        self.client.post(reverse('create_post'), {
            'status': 'lost',
            'title': 'Lost Umbrella',
            'location': 'Bus Stop',
            'description': 'Blue umbrella',
        })
        response = self.client.get(reverse('dashboard'))
        self.assertContains(response, 'Lost Umbrella')
