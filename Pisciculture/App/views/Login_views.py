# App/views/Login_views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from ..forms.utilisateur_form import UtilisateurForm, LoginForm
from ..models.utilisateur import Utilisateur
from django.db.models.functions import TruncMonth
from django.db.models import Sum, F
from django.http import JsonResponse

def login_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'admin':
            return redirect('admin_dashboard')
        else:
            return redirect('utilisateur_dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            try:
                user = Utilisateur.objects.get(username=username)
                if user.check_password(password):
                    if user.is_active:
                        login(request, user)
                        user.derniere_connexion = timezone.now()
                        user.save()
                        if user.role == 'admin':
                            return redirect('admin_dashboard')
                        else:
                            return redirect('utilisateur_dashboard')
                    else:
                        messages.error(request, "Ce compte est désactivé.")
                else:
                    messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
            except Utilisateur.DoesNotExist:
                messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})

def inscription_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'admin':
            return redirect('admin_dashboard')
        else:
            return redirect('utilisateur_dashboard')
    
    if request.method == 'POST':
        form = UtilisateurForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Compte créé avec succès ! Veuillez vous connecter.")
            return redirect('login')
        else:
            messages.error(request, "Erreur lors de la création du compte.")
    else:
        form = UtilisateurForm()
    return render(request, 'inscription_modern.html', {'form': form})

@login_required
def admin_dashboard(request):
    if request.user.role != 'admin':
        messages.error(request, "Accès non autorisé.")
        return redirect('utilisateur_dashboard')
    
    # Récupérer les statistiques pour le dashboard
    from ..models.bassin import Bassin
    from ..models.poisson import Poisson
    from ..models.employe import Employe
    from ..models.aliment import Aliment
    from ..models.bassin_poisson import BassinPoisson
    from ..models.lot_poisson import LotPoisson
    from ..models.suivie_bassin import SuivieBassin
    from ..models.mouvement_stock_aliment import MouvementStockAliment
    from ..models.transactions import Transactions
    from ..models.vente import Vente
    from ..models.employe import Employe
    from django.db.models import Sum, Count, Avg, F, Q
    from django.utils import timezone
    from datetime import timedelta
    import calendar
    
    # ===== KPI PRINCIPAUX =====
    aujourd_hui = timezone.now().date()
    debut_mois = aujourd_hui.replace(day=1)
    debut_annee = aujourd_hui.replace(month=1, day=1)
    
    # === INDICATEURS FINANCIERS ===
    # Chiffre d'affaires
    ca_mois = Vente.objects.filter(
        date_vente__gte=debut_mois
    ).aggregate(total=Sum('prix_total'))['total'] or 0
    
    ca_annee = Vente.objects.filter(
        date_vente__gte=debut_annee
    ).aggregate(total=Sum('prix_total'))['total'] or 0
    
    # Dépenses du mois (toutes les transactions de type 'depense' du mois)
    depenses_mois = Transactions.objects.filter(
        categorie_id__type='depense',
        date__gte=debut_mois
    ).aggregate(total=Sum('montant'))['total'] or 0
    
    # Bénéfice et marge
    benefice_mois = ca_mois - depenses_mois
    marge_beneficiaire = (benefice_mois / ca_mois * 100) if ca_mois > 0 else 0
    
    # === INDICATEURS DE PRODUCTION ===
    # Production totale (estimation basée sur les lots)
    production_kg = LotPoisson.objects.filter(
        quantite_actuelle__gt=0
    ).aggregate(
        total_kg=Sum(F('quantite_actuelle') * F('poids_unitaire_initial'))
    )['total_kg'] or 0
    
    # Taux d'occupation des bassins
    total_bassins = Bassin.objects.count()
    bassins_occupes = BassinPoisson.objects.filter(statut='actif').count()
    taux_occupation = (bassins_occupes / total_bassins * 100) if total_bassins > 0 else 0
    
    # === GESTION DES STOCKS ===
    # Inventaire par espèce
    inventaire_especes = {}
    for poisson in Poisson.objects.all():
        total_poissons_espece = LotPoisson.objects.filter(
            id_poisson=poisson,
            quantite_actuelle__gt=0
        ).aggregate(total=Sum('quantite_actuelle'))['total'] or 0
        inventaire_especes[poisson.nom_commun] = total_poissons_espece
    
    # === SUIVI FINANCIER ===
    # Total des ventes (toutes les ventes)
    total_ventes = Vente.objects.aggregate(total=Sum('prix_total'))['total'] or 0
    
    # Total des dépenses (toutes les transactions de type 'depense')
    total_depenses = Transactions.objects.filter(
        categorie_id__type='depense'
    ).aggregate(total=Sum('montant'))['total'] or 0
    
    # Total des gains (toutes les transactions de type 'gain')
    total_gains = Transactions.objects.filter(
        categorie_id__type='gain'
    ).aggregate(total=Sum('montant'))['total'] or 0
    
    # Répartition des dépenses par catégorie (ce mois)
    depenses_par_categorie = {}
    from ..models.categories_budget import CategoriesBudget
    categories_depenses = CategoriesBudget.objects.filter(type='depense')
    
    for categorie in categories_depenses:
        montant = Transactions.objects.filter(
            categorie_id=categorie,
            date__gte=debut_mois
        ).aggregate(total=Sum('montant'))['total'] or 0
        if montant > 0:
            depenses_par_categorie[categorie.libelle] = montant
    
    # === GESTION DES RESSOURCES ===
    # Stock d'aliments
    stock_aliments = MouvementStockAliment.objects.filter(
        type_mouvement='entree'
    ).aggregate(total=Sum('quantite_aliment'))['total'] or 0
    
    sorties_aliments = MouvementStockAliment.objects.filter(
        type_mouvement='sortie'
    ).aggregate(total=Sum('quantite_aliment'))['total'] or 0
    
    stock_aliments_disponible = stock_aliments - sorties_aliments
    
    # Coût alimentaire par kg de poisson
    cout_alimentation_mois = MouvementStockAliment.objects.filter(
        type_mouvement='sortie',
        date__gte=debut_mois
    ).aggregate(total=Sum('prix_total'))['total'] or 0
    
    cout_par_kg = (cout_alimentation_mois / production_kg) if production_kg > 0 else 0
    
    # === ALERTES ===
    # Bassins nécessitant attention
    bassins_critiques = []
    for bp in BassinPoisson.objects.filter(statut='actif'):
        derniere_mesure = SuivieBassin.objects.filter(
            id_bassin_poisson=bp
        ).order_by('-date').first()
        
        if not derniere_mesure or derniere_mesure.date < aujourd_hui - timedelta(days=2):
            bassins_critiques.append(bp)
    
    # Aliments en rupture
    aliments_rupture = []
    for aliment in Aliment.objects.all():
        entrees = MouvementStockAliment.objects.filter(
            aliment=aliment,
            type_mouvement='entree'
        ).aggregate(total=Sum('quantite_aliment'))['total'] or 0
        
        sorties = MouvementStockAliment.objects.filter(
            aliment=aliment,
            type_mouvement='sortie'
        ).aggregate(total=Sum('quantite_aliment'))['total'] or 0
        
        stock_actuel = entrees - sorties
        if stock_actuel <= aliment.seuil_kg:
            aliments_rupture.append({
                'aliment': aliment,
                'stock': stock_actuel,
                'seuil': aliment.seuil_kg
            })
    
    # === DONNÉES POUR GRAPHIQUES ===
    # Évolution des ventes et bénéfices par mois (dynamique selon la période)
    from collections import OrderedDict
    ventes_mois = (
        Vente.objects
        .annotate(mois=TruncMonth('date_vente'))
        .values('mois')
        .order_by('mois')
        .distinct()
    )
    evolution_ventes = []
    for v in ventes_mois:
        mois = v['mois']
        ventes = Vente.objects.filter(date_vente__year=mois.year, date_vente__month=mois.month).aggregate(total=Sum('prix_total'))['total'] or 0
        depenses = Transactions.objects.filter(
            categorie_id__type='depense',
            date__year=mois.year,
            date__month=mois.month
        ).aggregate(total=Sum('montant'))['total'] or 0
        benefices = ventes - depenses
        evolution_ventes.append({
            'mois': mois.strftime('%b'),
            'ventes': float(ventes),
            'benefices': float(benefices)
        })
    
    # Évolution de la croissance (poisson vs alimentation) - 12 derniers mois
    donnees_croissance_12m = []
    for i in range(12):
        date = aujourd_hui - timedelta(days=30*i)
        
        # Production de poissons pour ce mois
        production_poissons = LotPoisson.objects.filter(
            date_creation__year=date.year,
            date_creation__month=date.month
        ).aggregate(
            total=Sum('quantite_initiale')
        )['total'] or 0
        
        # Consommation d'aliments pour ce mois
        consommation_aliments = MouvementStockAliment.objects.filter(
            type_mouvement='sortie',
            date__year=date.year,
            date__month=date.month
        ).aggregate(
            total=Sum('quantite_aliment')
        )['total'] or 0
        
        donnees_croissance_12m.append({
            'mois': date.strftime('%m/%Y'),
            'poissons': float(production_poissons),
            'alimentation': float(consommation_aliments)
        })
    donnees_croissance_12m.reverse()
    
    # === TAUX DE MORTALITÉ ===
    # Calculer le taux de mortalité basé sur les lots
    total_poissons_initiaux = LotPoisson.objects.aggregate(
        total=Sum('quantite_initiale')
    )['total'] or 0
    
    total_poissons_actuels = LotPoisson.objects.filter(
        quantite_actuelle__gt=0
    ).aggregate(
        total=Sum('quantite_actuelle')
    )['total'] or 0
    
    total_morts = total_poissons_initiaux - total_poissons_actuels
    taux_mortalite = (total_morts / total_poissons_initiaux * 100) if total_poissons_initiaux > 0 else 0
    
    # === ACTIVITÉS RÉCENTES ===
    dernieres_ventes = Vente.objects.select_related().order_by('-date_vente')[:5]
    dernieres_mesures = SuivieBassin.objects.select_related(
        'id_bassin_poisson__id_bassin',
        'id_bassin_poisson__id_lot_poisson__id_poisson'
    ).order_by('-date')[:5]
    
    # Achats et sorties d'aliments récents
    derniers_achats_aliments = MouvementStockAliment.objects.filter(
        type_mouvement='entree'
    ).select_related('aliment').order_by('-date')[:5]
    
    dernieres_sorties_aliments = MouvementStockAliment.objects.filter(
        type_mouvement='sortie'
    ).select_related('aliment').order_by('-date')[:5]
    
    context = {
        # === KPI PRINCIPAUX ===
        'ca_mois': ca_mois,
        'ca_annee': ca_annee,
        'benefice_mois': benefice_mois,
        'marge_beneficiaire': marge_beneficiaire,
        'production_kg': production_kg,
        'taux_occupation': taux_occupation,
        
        # === INDICATEURS FINANCIERS ===
        'total_ventes': total_ventes,
        'depenses_mois': depenses_mois,
        'cout_par_kg': cout_par_kg,
        'total_depenses': total_depenses,
        'total_gains': total_gains,
        'depenses_par_categorie': depenses_par_categorie,
        
        # === GESTION DES STOCKS ===
        'inventaire_especes': inventaire_especes,
        'stock_aliments_disponible': stock_aliments_disponible,
        
        # === ALERTES ===
        'bassins_critiques': bassins_critiques,
        'aliments_rupture': aliments_rupture,
        
        # === DONNÉES GRAPHIQUES ===
        'evolution_ventes': evolution_ventes,
        'donnees_croissance_12m': donnees_croissance_12m,
        
        # === TAUX DE MORTALITÉ ===
        'taux_mortalite': taux_mortalite,
        'total_morts': total_morts,
        
        # === ACTIVITÉS RÉCENTES ===
        'dernieres_ventes': dernieres_ventes,
        'dernieres_mesures': dernieres_mesures,
        'derniers_achats_aliments': derniers_achats_aliments,
        'dernieres_sorties_aliments': dernieres_sorties_aliments,
        
        # === STATISTIQUES GÉNÉRALES ===
        'total_bassins': total_bassins,
        'bassins_occupes': bassins_occupes,
        'total_employes': Employe.objects.count(),
    }
    
    return render(request, 'admin/admin_dashboard_modern.html', context)

@login_required
def admin_dashboard_api(request):
    """API pour récupérer les données filtrées du dashboard"""
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Accès non autorisé'}, status=403)
    
    # Récupérer les paramètres de filtrage
    date_debut = request.GET.get('date_debut')
    date_fin = request.GET.get('date_fin')
    
    if not date_debut or not date_fin:
        return JsonResponse({'error': 'Dates manquantes'}, status=400)
    
    # Importer les modèles nécessaires
    from ..models.vente import Vente
    from ..models.transactions import Transactions
    from ..models.categories_budget import CategoriesBudget
    from django.db.models import Sum
    from django.http import JsonResponse
    
    # Calculer les totaux filtrés
    total_ventes = Vente.objects.filter(
        date_vente__gte=date_debut,
        date_vente__lte=date_fin
    ).aggregate(total=Sum('prix_total'))['total'] or 0
    
    total_depenses = Transactions.objects.filter(
        categorie_id__type='depense',
        date__gte=date_debut,
        date__lte=date_fin
    ).aggregate(total=Sum('montant'))['total'] or 0
    
    total_gains = Transactions.objects.filter(
        categorie_id__type='gain',
        date__gte=date_debut,
        date__lte=date_fin
    ).aggregate(total=Sum('montant'))['total'] or 0
    
    # CA annuel (calculé sur l'année de la date de fin)
    from datetime import datetime
    date_fin_obj = datetime.strptime(date_fin, '%Y-%m-%d')
    debut_annee = date_fin_obj.replace(month=1, day=1).strftime('%Y-%m-%d')
    
    ca_annee = Vente.objects.filter(
        date_vente__gte=debut_annee,
        date_vente__lte=date_fin
    ).aggregate(total=Sum('prix_total'))['total'] or 0
    
    # Répartition des dépenses par catégorie
    depenses_par_categorie = {}
    categories_depenses = CategoriesBudget.objects.filter(type='depense')
    
    for categorie in categories_depenses:
        montant = Transactions.objects.filter(
            categorie_id=categorie,
            date__gte=date_debut,
            date__lte=date_fin
        ).aggregate(total=Sum('montant'))['total'] or 0
        
        if montant > 0:
            depenses_par_categorie[categorie.libelle] = float(montant)
    
    # Calculer le bénéfice et la marge
    benefice = total_ventes - total_depenses
    marge_beneficiaire = (benefice / total_ventes * 100) if total_ventes > 0 else 0
    
    # Générer l'évolution ventes/bénéfices par mois pour la période filtrée
    ventes_mois = (
        Vente.objects.filter(
            date_vente__gte=date_debut,
            date_vente__lte=date_fin
        )
        .annotate(mois=TruncMonth('date_vente'))
        .values('mois')
        .order_by('mois')
        .distinct()
    )
    evolution_ventes = []
    for v in ventes_mois:
        mois = v['mois']
        ventes = Vente.objects.filter(date_vente__year=mois.year, date_vente__month=mois.month).aggregate(total=Sum('prix_total'))['total'] or 0
        depenses = Transactions.objects.filter(
            categorie_id__type='depense',
            date__year=mois.year,
            date__month=mois.month
        ).aggregate(total=Sum('montant'))['total'] or 0
        benefices = ventes - depenses
        evolution_ventes.append({
            'mois': mois.strftime('%b'),
            'ventes': float(ventes),
            'benefices': float(benefices)
        })
    
    return JsonResponse({
        'total_ventes': float(total_ventes),
        'total_depenses': float(total_depenses),
        'total_gains': float(total_gains),
        'ca_annee': float(ca_annee),
        'benefice': float(benefice),
        'marge_beneficiaire': float(marge_beneficiaire),
        'depenses_par_categorie': depenses_par_categorie,
        'evolution_ventes': evolution_ventes,
    })

@login_required
def utilisateur_dashboard(request):
    if request.user.role != 'utilisateur':
        messages.error(request, "Accès non autorisé.")
        return redirect('admin_dashboard')
    return render(request, 'utilisateur/utilisateur_dashboard_modern.html')

def logout_view(request):
    logout(request)
    return redirect('home')