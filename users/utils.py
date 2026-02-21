from .models import ActivityLog

def log_user_activity(action_name):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            # Jalankan fungsinya dulu
            response = view_func(request, *args, **kwargs)
            
            # Catat aktivitasnya jika user sudah login
            if request.user.is_authenticated:
                ActivityLog.objects.create(
                    user=request.user,
                    action=action_name,
                    ip_address=request.META.get('REMOTE_ADDR')
                )
            return response
        return _wrapped_view
    return decorator