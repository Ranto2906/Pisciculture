from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def access_denied(request):
    """
    Vue pour afficher la page d'accès refusé
    """
    return render(request, 'error/access_denied.html')

def page_not_found(request, exception=None):
    """
    Vue pour la page 404
    """
    return render(request, 'error/404.html', status=404)

def server_error(request):
    """
    Vue pour la page 500
    """
    return render(request, 'error/500.html', status=500)

def permission_denied(request, exception=None):
    """
    Vue pour la page 403 (permission refusée)
    """
    return render(request, 'error/access_denied.html', status=403) 