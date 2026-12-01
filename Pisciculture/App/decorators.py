from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from functools import wraps

def admin_required(view_func):
    """
    Décorateur pour vérifier que l'utilisateur est un administrateur.
    Redirige vers la page d'accès refusé si ce n'est pas le cas.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        if request.user.role != 'admin':
            messages.error(request, "Vous n'êtes pas autorisé à accéder à cette page. Seuls les administrateurs peuvent y accéder.")
            return redirect('access_denied')
        
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def utilisateur_required(view_func):
    """
    Décorateur pour vérifier que l'utilisateur est un utilisateur normal.
    Redirige vers la page d'accès refusé si ce n'est pas le cas.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        if request.user.role != 'utilisateur':
            messages.error(request, "Vous n'êtes pas autorisé à accéder à cette page. Seuls les utilisateurs peuvent y accéder.")
            return redirect('access_denied')
        
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def role_required(allowed_roles):
    """
    Décorateur pour vérifier que l'utilisateur a un rôle spécifique.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, "Vous devez être connecté pour accéder à cette page.")
                return redirect('login')
            
            if request.user.role not in allowed_roles:
                messages.error(request, f"Vous n'êtes pas autorisé à accéder à cette page. Rôles autorisés : {', '.join(allowed_roles)}")
                return redirect('access_denied')
            
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator 