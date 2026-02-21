# import
from rest_framework_simplejwt.authentication import JWTAuthentication # Kelas induknya
from rest_framework.exceptions import AuthenticationFailed # Untuk lempar error ke user
from django.conf import settings # Untuk akses nama cookie di settings.py


class CustomJWTAuthentication(JWTAuthentication):
    
    def authenticate(self, request):
        # Ambil token dari cookie
        raw_token = request.COOKIES.get(settings.SIMPLE_JWT['AUTH_COOKIE'])
        if raw_token:
            print(f"DEBUG: Token ditemukan: {raw_token[:10]}...") 
        else:
            print("DEBUG: Tidak ada token ditemukan di Cookie")
            return None
        # Validasi token menggunakan metode dari JWTAuthentication
        try:
            validated_token = self.get_validated_token(raw_token)
            print("DEBUG: Token Valid!")
            return self.get_user(validated_token), validated_token
        except Exception as e:
            print(f"DEBUG: Token Gagal Validasi karena: {str(e)}")
            raise AuthenticationFailed(str(e))