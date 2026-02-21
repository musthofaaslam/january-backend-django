from django.test import TestCase
from django.contrib.auth import get_user_model
from users.serializers import RegisterSerializer, MyTokenSerializer

User = get_user_model()

class RegisterSerializerTest(TestCase):
    def test_serializer_valid_data(self):
        data = {
            "email" : "admin123@gmail.com",
            "password" : "passwordku123",
            "password_confirm" : "passwordku123"
        }
        
        serializer = RegisterSerializer(data= data)
        # cek apakah benar
        self.assertTrue(serializer.is_valid()) # true harus benar
        
    def test_serializer_mismatch_data(self):
        data = {
            "email" : "admin123@gmail.com",
            "password" : "passwordku",
            "password_confirm" : "passwordku123"
        }
        
        serializer = RegisterSerializer(data= data)
        # cek apakah salah
        self.assertFalse(serializer.is_valid()) # falseharus salah
        
        self.assertIn('non_field_errors', serializer.errors) # masukkan non field error
        #non field itu muncul diatas form
        
    def test_serializer_invalid_email(self):
        data = {
                "email" : "admin123-tanpa-fomat-gmail", #data yang salah
                "password" : "passwordku123",
                "password_confirm" : "passwordku123"
            }  
        serializer = RegisterSerializer(data= data)
        # cek apakah benar
        self.assertFalse(serializer.is_valid()) # true harus salah
        self.assertIn('email', serializer.errors) # masukkan error ke field email
        
    def test_serializer_missing_fields(self):
        """Skenario: Kirim data kosong (Siksa 3)"""
        serializer = RegisterSerializer(data={}) 
        # cek apakah salah
        self.assertFalse(serializer.is_valid()) # false harus salah
        # Pastikan dia protes karena field wajib nggak ada
        self.assertIn('email', serializer.errors) # masukkan error ke email
        self.assertIn('password', serializer.errors) # massukan error ke field password
        
        
class MyTokenSerializerTest(TestCase):
    def setUp(self):
        # Buat user untuk bahan test
        self.user_password = "password123"
        self.user = User.objects.create_user(
            email="tester@gmail.com",
            password=self.user_password,
            is_staff=True # Kita set staff supaya role-nya jadi 'admin'
        )
        
        # Data yang biasanya dikirim user saat login
        self.serializer_data = {
            "email": "tester@gmail.com",
            "password": self.user_password
        }

    def test_serializer_payload_contains_custom_data(self):
        """Tes apakah data 'role' masuk ke dalam payload token"""
        serializer = MyTokenSerializer()
        token = serializer.get_token(self.user)
        
        # Cek apakah 'role' ada di payload token
        self.assertEqual(token['role'], "admin")

    def test_serializer_returns_email_in_response(self):
        """Tes apakah 'email' muncul di response body (JSON)"""
        serializer = MyTokenSerializer(data=self.serializer_data)
        
        # Serializer harus valid dulu sebelum bisa akses .validated_data
        self.assertTrue(serializer.is_valid())
        
        # Karena kita override method validate, kita panggil validate-nya
        result = serializer.validate(self.serializer_data)
        
        # Cek apakah email muncul di hasil akhir
        self.assertEqual(result['email'], self.user.email)
        # Pastikan token (access & refresh) juga ada di sana
        self.assertIn('access', result)
        self.assertIn('refresh', result)