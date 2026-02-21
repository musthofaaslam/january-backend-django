from django.contrib.auth import get_user_model
from django.test import TestCase
from django.db.utils import IntegrityError #tersambung ke database

User = get_user_model()

class UserModelTest(TestCase):
    
    """menyiapkan data """
    def setUp(self):
        self.userData= {
            "email" : "test@gmail.com",
            "password" : "passwordku123"
        }
        
    """test create user"""
    def test_create_user_successfull(self):
        # buat user
        user = User.objects.create_user(**self.userData)
        
        # assert
        self.assertEqual(user.email, self.userData['email'] ) #cek apakah sama
        self.assertTrue(user.is_active) #cek apakah user active
        
        #cek apakah tidak sama
        self.assertNotEqual(user.password, self.userData['password']) # sudah di hash
        
    
    def test_email_unique(self):
        # buat user
        User.objects.create_user(**self.userData)
        
        with self.assertRaises(IntegrityError):
            # ketika ada error kirim integrity error
            User.objects.create_user(**self.userData)
            
    def test_user_str_email(self):
        user = User.objects.create_user(**self.userData)
        
        self.assertEqual(str(user), self.userData['email'])
        
    def test_user_default_verified_false(self):
        """Pastikan user baru tidak langsung verified (is_verified=False)"""
        user = User.objects.create_user(**self.userData)
        # Sesuai logika Login kita: user harus verifikasi email dulu
        self.assertFalse(user.is_verified)