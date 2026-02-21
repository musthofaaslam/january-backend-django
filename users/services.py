# setting dasar
import environ
from django.conf import settings

# import model user
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model 

# untuk generate token  
from django.contrib.auth.tokens import default_token_generator

# untuk buat url dianmis
from django.urls import reverse

# simple jwt
from rest_framework_simplejwt.tokens import RefreshToken # untuk membuat token access dan refresh

# untuk kirim email
from django.core.mail import EmailMultiAlternatives
from django.utils.html import strip_tags # untuk bikin plain text dari html (isi email)

# inisialisasi env
env = environ.Env()

# inisialisasi model user
User = get_user_model()


"""
registrasi fitur 
"""

def register_user_service(email, password):
    # create user baru
    user = User.objects.create_user(email=email, password=password , is_verified=False)
    
    # generate token verifikasi
    token = default_token_generator.make_token(user) # token string
    
    # kirim email verifikasi
    send_activation_email_service(user, token) # parameter untuk user dan token pada url
    
    return user

def activate_user_service(user_id, token):
    try:
        user = User.objects.get(id=user_id) # ambil berdasarkan id
    except User.DoesNotExist:
        return False
    # methode untuk cek token
    if default_token_generator.check_token(user, token):
        user.is_verified = True
        user.save()
        return True
    
    return False

def send_activation_email_service(user, token):
    # Membuat URL aktivasi
    domain = f"http://{settings.SITE_DOMAIN}"
    
    # path untuk reverse url
    path = reverse('activate-account', kwargs={'user_id': user.id, 'token': token})
    
    # wadah lengkap url
    activation_url = f"{domain}{path}"

    subject = "Aktivasi Akun Toko Hadroh Anda"
    
    # Buat versi HTML
    html_content = f"""
    <p>Halo {user.email},</p>
    <p>Terima kasih telah mendaftar. Klik tombol di bawah untuk aktivasi:</p>
    <a href="{activation_url}" style="background: #F2711C; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
        Aktivasi Akun
    </a>
    """
    text_content = strip_tags(html_content) # Versi plain text untuk cadangan

    # Kirim email
    email = EmailMultiAlternatives(
        subject,
        text_content,
        settings.EMAIL_HOST_USER,
        [user.email]
    )
    email.attach_alternative(html_content, "text/html")
    email.send()
    
    
    
# login fitur
def set_auth_cookies(response, access_token, refresh_token):
    cookie_settings = {
        'httponly': settings.SIMPLE_JWT.get('AUTH_COOKIE_HTTP_ONLY', True),
        'samesite': settings.SIMPLE_JWT.get('AUTH_COOKIE_SAMESITE', 'Lax'),
        'secure': settings.SIMPLE_JWT.get('AUTH_COOKIE_SECURE', False),
        'path': settings.SIMPLE_JWT.get('AUTH_COOKIE_PATH', '/'),
    }
    response.set_cookie(
        key = settings.SIMPLE_JWT['AUTH_COOKIE'],
        value = access_token,
        **cookie_settings # ambil semua cookie settings 
    )
    response.set_cookie(
        key = 'refresh_token',
        value = refresh_token,  
        **cookie_settings
    )   
    return response

def blacklist_refresh_token(refresh_token):
    try:
        token = RefreshToken(refresh_token) #buat token refresh dan access
        token.blacklist() # blacklist
    except Exception as e:
        print(f"Error blacklisting token: {e}") 
        
def delete_auth_cookies(response):
    response.delete_cookie(settings.SIMPLE_JWT['AUTH_COOKIE'], path='/')
    response.delete_cookie('refresh_token', path='/')
    return response