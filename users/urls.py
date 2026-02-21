from django.urls import path
from .views import ActivateAccountView, RegisterView, TokenObtainPairViewCustom,UserRefreshTokenView,LogoutView, GoogleView,ProfileView

urlpatterns = [
    # register 
    path('activate/<int:user_id>/<str:token>/', ActivateAccountView.as_view(), name='activate-account'),
    path('register/', RegisterView.as_view(), name='register'),
    
    # login
    path('login/', TokenObtainPairViewCustom.as_view(), name='token_obtain_pair'),
    path('login/google/', GoogleView.as_view(), name='google_login'),
    
    # refresh dan blacklist
    path('login/refresh/', UserRefreshTokenView.as_view(), name='token_refresh'),   
    path('logout/', LogoutView.as_view(), name='logout'),
    
    # profile
    path('profile/', ProfileView.as_view(), name='profile'),
    
    # remember me
    
    
]