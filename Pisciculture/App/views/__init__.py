# App/views/__init__.py
from django.http import HttpResponse
from django.shortcuts import render
from .CRUD_Base import *  # Import CRUD views from CRUD_Base.py
from .RH_views import *  # Import RH views from RH_views.py
from .Login_views import *  # Import the login view
from .list_views import *  # Import list views
from .transactions_views import *
from .vente_view import *
from .stock_aliment_views import *  # Import stock aliment views
from .sortie_aliment_views import *
from .suivie_bassin_views import *  # Import suivi bassin views
from .stock_poisson_views import *  # Import stock poisson views
from .nourriture_suggestion_views import *  # Import nourriture suggestion views
from .croissance_analyse_views import *  # Import croissance analyse views

def home(request):
    return render(request, "home.html")