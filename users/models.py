from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.conf import settings


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email wajib diisi')
        
        email = self.normalize_email(email)
        
        # Pastikan username tidak ikut masuk jika ada library luar yang mencoba mengirimnya
        extra_fields.pop('username', None)
        
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin') # Default role untuk superuser
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_verified', True)
        return self.create_user(email, password, **extra_fields)

class User(AbstractUser):
    # membuat semua choice 
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('customer', 'Customer'),
    )
    
    # field yang di custom
    username = None  # Menghilangkan field username bawaan
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255) # Menggantikan first/last name jika butuh satu field
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='customer')
    is_verified = models.BooleanField(default=False)
    
    
    # varialble inti untuk konfigurasi user model
    USERNAME_FIELD = 'email' #pake email untuk login
    REQUIRED_FIELDS = ['full_name'] # Field yang diminta saat createsuperuser lewat terminal


    # helper manager
    objects = UserManager()
        # penting untuk create user dan superuser dengan email
        # default pembuatan pake username
        # untuk membuat user tanpa username
        
    # helper methode
    def __str__(self):
        return self.email
        # Fungsinya adalah menentukan teks apa yang muncul saat kamu melihat user di panel Admin atau saat melakukan print(user)


"""
model untuk menyimpan log aktivitas user, seperti login, logout, dan aktivitas penting lainnya.
Model ini akan membantu kita untuk memantau aktivitas user dan juga bisa digunakan untuk keperlu
"""       
class ActivityLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=255)
    ipAddres = models.GenericIPAddressField()
    agent =models.TextField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "User Activity Log"
        ordering = ['-timestamp']
        
    def __str__(self):
        return f"{self.user} - {self.action} ({self.timestamp})"
        
        
class FailedLoginAttempt(models.Model):
    ip_address = models.GenericIPAddressField()
    email = models.EmailField(max_length=255, null=True, blank=True)
    count = models.PositiveIntegerField(default=1)
    last_attempt = models.DateTimeField(auto_now=True)
    is_blocked = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.ip_address} - {self.email} ({self.count} attempts)"