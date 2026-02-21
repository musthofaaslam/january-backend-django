# middleware.py
from .models import FailedLoginAttempt
from django.http import JsonResponse

class BruteForceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # 1. Cek apakah IP ini sudah diblokir sebelum memproses request
        ip = request.META.get('REMOTE_ADDR')
        attempt = FailedLoginAttempt.objects.filter(ip_address=ip, is_blocked=True).first()
        
        if attempt:
            return JsonResponse({'error': 'Too many attempts. Your IP is temporarily blocked.'}, status=403)

        response = self.get_response(request)

        # 2. Jika request ke login dan hasilnya gagal (401)
        if request.path == '/users/login/' and response.status_code == 401:
            self.log_failed_attempt(request)

        return response

    def log_failed_attempt(self, request):
        ip = request.META.get('REMOTE_ADDR')
        email = request.POST.get('email')
        
        attempt, created = FailedLoginAttempt.objects.get_or_create(ip_address=ip)
        
        if not created:
            attempt.count += 1
            # Jika gagal lebih dari 5 kali, tandai sebagai diblokir
            if attempt.count >= 5:
                attempt.is_blocked = True
            attempt.save()