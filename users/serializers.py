# wajib jika pakai serializer
from rest_framework import serializers

# import model user
from django.contrib.auth.models import User # model user 
from django.contrib.auth import get_user_model

# ketika pakai token
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


# mencegah import berulang
# bair bisa dipake di banyak tempat
# gampang integrasi dengan library lain
User = get_user_model()


# serializer untuk register manual
class RegisterSerializer(serializers.ModelSerializer):
    # custom field
    password = serializers.CharField(write_only=True, min_length=8)
    # password_confirm = serializers.CharField(write_only=True)
    
    # meta class untuk konfigurasi serializer
    class Meta :
        model = User
        fields = ['email', 'password']
        
    # methode helper 
    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email ini sudah terdaftar.")
        return value
        # field level validatidation
        
    # def validate(self, data):
    #     if data['password'] != data['password_confirm']:
    #         raise serializers.ValidationError("Password tidak cocok.")
    #     return data
        # object level validation
        
        
# serializer login manuat 
class MyTokenSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        # untuk ditaruh di dalam payload token itu sendiri
        token = super().get_token(user)
        token['role'] = "admin" if user.is_staff else "customer"
        
        return token    
    
    def validate(self, attrs):
        # untuk ditaruh di response body, bukan di dalam token
        data =  super().validate(attrs)
        data['email'] = self.user.email
        
        return data