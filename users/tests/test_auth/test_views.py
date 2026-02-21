from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model

# membuat token manual tanpa bertanya password
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

class RegisterViewTest(APITestCase):
    def setUp(self):
        self.register_url = reverse('register')
        self.valid_payload = {
            "email" : "test@gmail.com",
            "password" : "passwordku123",
            "password_confirm" : "passwordku123"
        } 
        
    def test_register_api_success(self):
        response = self.client.post(self.register_url, self.valid_payload, format= "json")
        
        # cek
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        self.assertIn('message', response.data)
        
    def test_register_api_duplicate_email(self):
        self.client.post(self.register_url, self.valid_payload, format= "json")
        
        response = self.client.post(self.register_url, self.valid_payload, format= "json")
        
        self.assertEqual(status.HTTP_400_BAD_REQUEST, response.status_code)
        
    def test_register_api_not_allowed(self):
        response = self.client.get(self.register_url, self.valid_payload, format= "json")
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        
    def test_register_throttle_limit(self):
        for i in range(5):
            self.client.post(self.register_url, self.valid_payload, format= "json")
            
        response = self.client.post(self.register_url, self.valid_payload, format= "json")
        
        self.assertEqual(status.HTTP_429_TOO_MANY_REQUESTS, response.status_code)
        self.assertIn('detail', response.data)
        

class LoginView(APITestCase):
    def setUp(self): # <--- Perhatikan 'U' besar
        # 1. Simpan URL
        self.login_url = reverse('token_obtain_pair')
        
        # 2. Buat User asli di Database (untuk bahan autentikasi)
        self.user_password = "passwordku123"
        self.user = User.objects.create_user(
            email="test@gmail.com",
            password=self.user_password,
            is_verified=True # Default kita set True
        )
        
        # 3. Data mentah yang akan dikirim oleh React/Postman
        self.valid_data_login = {
            "email" : "test@gmail.com",
            "password" : self.user_password,
        }

    def test_login_sets_cookies(self):
        # Kita pakai data valid yang sudah di-set di setUp
        response = self.client.post(self.login_url, self.valid_data_login, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Cek cookie (Sesuai settingan SIMPLE_JWT['AUTH_COOKIE'])
        self.assertIn('access_token', response.cookies)
        self.assertIn('refresh_token', response.cookies)
        # Cek body JSON (Harus bersih dari token sesuai logika Ninja Auth kita)
        self.assertNotIn('access', response.data)
        self.assertNotIn('refresh', response.data)

    def test_login_failed_user_not_found(self):
        # Copy data asli tapi ubah emailnya jadi yang tidak ada di DB
        data = self.valid_data_login.copy()
        data['email'] = 'tidakada@gmail.com'
        
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_failed_password_wrong(self):
        data = self.valid_data_login.copy()
        data['password'] = 'passwordsalah'
        
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_user_not_verified(self):
        # Ubah user yang ada di DB jadi belum verifikasi
        self.user.is_verified = False
        self.user.save()
        
        response = self.client.post(self.login_url, self.valid_data_login, format='json')
        
        # Sesuai logika View kamu, harusnya 403 Forbidden
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data['is_verified'], False)
        
class AuthTokenView(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email= "test@gmail.com",
            password= "passwordku123",
            is_verified= True
        )
        
        self.refresh_token_url = reverse('token_refresh')
        self.logout_url = reverse('logout')
        
    def test_refresh_token_success(self):
        refresh = RefreshToken.for_user(self.user)
        refresh_str = str(refresh)
        self.client.cookies.load({
            'refresh_token': refresh_str,
        })
        response = self.client.post(self.refresh_token_url) # data tidak dikirim lewat body
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.assertIn('access_token', response.cookies)
        
    # def test_logout_and_blacklist_token(self):