# model
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model

# --- 1. DJANGO & DRF CORE ---
from django.conf import settings # untuk ambil pengaturan dari settings.py
from django.contrib.auth import authenticate # untuk autentikasi manual
from rest_framework import status # untuk response status code
from rest_framework.views import APIView # base class untuk bikin view API
from rest_framework.response import Response # untuk bikin response API
from rest_framework.permissions import AllowAny, IsAuthenticated # untuk atur permission akses

# --- 2. JWT (AUTHENTICATION) ---
from rest_framework_simplejwt.views import TokenObtainPairView # view untuk dapatkan token
from rest_framework_simplejwt.tokens import RefreshToken   # untuk buat & blacklist token
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken # untuk tangani error token


# --- 4. LOCAL MODULES (MILIK KAMU) ---
from .serializers import RegisterSerializer, MyTokenSerializer # custom serializer
from .services import (
    register_user_service, # fungsi registrasi
    activate_user_service, # fungsi aktivasi
    set_auth_cookies, # fungsi set cookie
    blacklist_refresh_token, # fungsi blacklist token
    delete_auth_cookies # fungsi hapus cookie
)

# google 
from google.oauth2 import id_token
from google.auth.transport import requests as requests_google

# rate limit
from .throttles import RegisterThrottle

User = get_user_model()

class RegisterView(APIView):
    permission_classes = [AllowAny] # siapa saja boleh akses
    throttle_classes = [RegisterThrottle] # rate limit
    
    def post(self, request):
        # 1. Validasi data menggunakan Serializer
        serializer = RegisterSerializer(data=request.data)
        
        try: 
            # cek apakah valid
            if serializer.is_valid():
                # 2. Ambil data bersih dari serializer
                clean_data = serializer.validated_data
                
                # 3. Panggil service untuk registrasi
                # user = register_user_service(**clean_data) pake ini jika ambil semua param
                user = register_user_service(
                    email=clean_data['email'],  
                    password=clean_data['password'],
                    # fullname=clean_data.get('fullname', None),
                )
                
                # kirim response berhasil
                return Response({
                    "message": "Registrasi berhasil! Silakan cek terminal/console untuk link aktivasi."
                }, status=status.HTTP_201_CREATED)
                
            # kirim response error validasi
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        except Exception as e:
            # kirim response gagal 
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class ActivateAccountView(APIView):
    def get(self, request, user_id, token):
        # Memanggil service untuk aktivasi
        success = activate_user_service(user_id, token)
        
        if success:
            return Response({"message": "Akun berhasil diaktifkan! Sekarang Anda bisa login."}, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Link aktivasi tidak valid atau sudah kedaluwarsa."}, status=status.HTTP_400_BAD_REQUEST)


    
# login view
class TokenObtainPairViewCustom(TokenObtainPairView):
    permission_classes= [AllowAny] # akses 
    serializer_class = MyTokenSerializer #serializer
    
    def post(self, request, *args, **kwargs):
        email = request.data.get('email') # ambil email dari request data
        password = request.data.get('password') # ambil password 
        
        # 1. Autentikasi manual dulu
        user = authenticate(email=email, password=password) # bawaan jwt
        
        if user is not None: # jika user ada
            # 2. Jika user ditemukan tapi BELUM verifikasi, TOLAK di sini
            if not getattr(user, 'is_verified', False): 
                return Response({
                    "detail": "Email belum diverifikasi. Silakan cek inbox Anda.",
                    "is_verified": False
                }, status=status.HTTP_403_FORBIDDEN)
        
        # super().post() --> validasi serializer, generate token, susun Response
        response= super().post(request, *args, **kwargs) 
        
        # ambil token dari response
        access_token = response.data.get('access', None)
        refresh_token = response.data.get('refresh', None)
        
        # set cookie
        if access_token and refresh_token:
            # panggil service
            set_auth_cookies(response, access_token, refresh_token)

        # pop response data supaya aman
        response.data.pop('access', None)
        response.data.pop('refresh', None)
        
        # kembalikan response
        return response

# Refresh and Blaklist
class UserRefreshTokenView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = [] 

    def post(self, request):
        refresh_token = request.COOKIES.get('refresh_token')

        if not refresh_token:
            return Response({"detail": "No refresh token found"}, status=401)

        try:
            # SimpleJWT akan otomatis menolak jika ini bukan RefreshToken
            refresh = RefreshToken(refresh_token) 
            
            response = Response({"message": "Refreshed"}, status=200)
            set_auth_cookies(response, str(refresh.access_token), str(refresh))
            return response

        except (TokenError, InvalidToken):
            # Jika token expired, atau SALAH TIPE (access token dikirim ke sini)
            res = Response({"detail": "Session expired"}, status=401)
            return delete_auth_cookies(res)
        
class LogoutView(APIView):
    def post(self, request):
        # Ambil refresh token dari cookie
        refresh_token = request.COOKIES.get('refresh_token')

        if refresh_token:
            # Blacklist refresh token
            blacklist_refresh_token(refresh_token) 

        # Buat response kosong
        response = Response({"message": "Logout berhasil."}, status=status.HTTP_200_OK)

        # Hapus cookie dengan meng-set expired
        response.delete_cookie(settings.SIMPLE_JWT['AUTH_COOKIE'])
        response.delete_cookie('refresh_token')

        return response

# google
class GoogleView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = [] #bebaskan dari pengecekan token lawas
    
    def post(self, request):
        try:
            token = request.data.get('token')
            
            id_info = id_token.verify_oauth2_token(
                token,
                requests_google.Request(),
                settings.GOOGLE_CLIENT_ID
            )   
            
            email= id_info['email']
            
            user = User.objects.filter(email= email).first()
            
            if not user :
                user = User.objects.create_user(
                    email=email,
                    is_verified= True
                )
                message= "selamat registrasi success"
            else: 
                message="login success"
            
            refresh = RefreshToken.for_user(user)
            
            response = Response({
                'message' : message,
                'user' : user.email
            }, status= 200)
            
            set_auth_cookies(response, str(refresh.access_token), str(refresh))
            
            return response
        except ValueError:
            return Response({"error": "Token Google tidak valid"}, status=400)

class ProfileView(APIView):
    # TAMBAHKAN INI: Hanya user dengan token/session valid yang boleh lewat
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            "id": user.id,
            "email": user.email,
            "role": getattr(user, 'role', 'user'), # Mengambil role jika ada
            "is_verified": getattr(user, 'is_verified', False)
        })
        
