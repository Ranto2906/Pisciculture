from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Avg, Max, Min, Count, F
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
import json
import csv
from io import StringIO

from ..models import (
    SuivieBassin, BassinPoisson, Bassin, Poisson, Employe,
    LotPoisson, TypeBassin
)

@login_required
def suivie_bassin_list(request):
    """
    Vue pour afficher la liste des suivis de bassins avec filtres et alertes
    """
    # Récupération des paramètres de filtrage
    bassin_id = request.GET.get('bassin')
    periode = request.GET.get('periode', '7jours')
    espece_id = request.GET.get('espece')
    parametre = request.GET.get('parametre')
    
    # Base query
    queryset = SuivieBassin.objects.select_related(
        'id_bassin_poisson__id_bassin',
        'id_bassin_poisson__id_lot_poisson__id_poisson',
        'id_employe'
    ).order_by('-date', '-id')
    
    # Filtres
    if bassin_id:
        queryset = queryset.filter(id_bassin_poisson__id_bassin_id=bassin_id)
    
    if espece_id:
        queryset = queryset.filter(id_bassin_poisson__id_lot_poisson__id_poisson_id=espece_id)
    
    # Filtre par période
    today = timezone.now().date()
    if periode == 'aujourdhui':
        queryset = queryset.filter(date=today)
    elif periode == '7jours':
        queryset = queryset.filter(date__gte=today - timedelta(days=7))
    elif periode == 'mois':
        queryset = queryset.filter(date__gte=today - timedelta(days=30))
    elif periode == 'personnalise':
        date_debut = request.GET.get('date_debut')
        date_fin = request.GET.get('date_fin')
        if date_debut and date_fin:
            queryset = queryset.filter(date__range=[date_debut, date_fin])
    
    # Filtres de date supplémentaires (indépendants de la période)
    date_debut = request.GET.get('date_debut')
    date_fin = request.GET.get('date_fin')
    if date_debut:
        queryset = queryset.filter(date__gte=date_debut)
    if date_fin:
        queryset = queryset.filter(date__lte=date_fin)
    
    # Filtre par paramètre critique
    if parametre:
        if parametre == 'temperature':
            queryset = queryset.filter(
                Q(temp__lt=F('id_bassin_poisson__id_lot_poisson__id_poisson__temp_min')) |
                Q(temp__gt=F('id_bassin_poisson__id_lot_poisson__id_poisson__temp_max'))
            )
        elif parametre == 'ph':
            queryset = queryset.filter(
                Q(ph__lt=F('id_bassin_poisson__id_lot_poisson__id_poisson__ph_min')) |
                Q(ph__gt=F('id_bassin_poisson__id_lot_poisson__id_poisson__ph_max'))
            )
        elif parametre == 'oxygene':
            queryset = queryset.filter(
                Q(oxygene__lt=F('id_bassin_poisson__id_lot_poisson__id_poisson__oxy_min'))
            )
    
    # Données pour les filtres
    bassins = Bassin.objects.all()
    especes = Poisson.objects.all()
    
    # Statistiques pour le tableau de bord
    stats = {
        'total_mesures': queryset.count(),
        'mesures_hors_normes': 0,
        'alertes_critiques': 0,
        'derniere_mesure': queryset.first()
    }
    
    # Calcul des alertes
    for mesure in queryset:
        poisson = mesure.id_bassin_poisson.id_lot_poisson.id_poisson
        if (mesure.temp < poisson.temp_min or mesure.temp > poisson.temp_max or
            mesure.ph < poisson.ph_min or mesure.ph > poisson.ph_max or
            mesure.oxygene < poisson.oxy_min):
            stats['mesures_hors_normes'] += 1
            if (mesure.temp < poisson.temp_min - Decimal('2') or mesure.temp > poisson.temp_max + Decimal('2') or
                mesure.ph < poisson.ph_min - Decimal('0.5') or mesure.ph > poisson.ph_max + Decimal('0.5') or
                mesure.oxygene < poisson.oxy_min - Decimal('1')):
                stats['alertes_critiques'] += 1
    
    context = {
        'objects': queryset,
        'model_name': 'suiviebassin',
        'fields': ['date', 'bassin', 'espece', 'temperature', 'ph', 'oxygene', 'poids_estime', 'poids_reel', 'nombre_mort', 'employe', 'statut'],
        'bassins': bassins,
        'poissons': especes,
        'especes': especes,
        'stats': stats,
        'filtres': {
            'bassin_id': bassin_id,
            'periode': periode,
            'espece_id': espece_id,
            'parametre': parametre,
            'date_debut': request.GET.get('date_debut'),
            'date_fin': request.GET.get('date_fin')
        }
    }
    
    # Utiliser le template moderne pour les utilisateurs
    if request.user.role == 'utilisateur':
        template_name = 'utilisateur/suivie_bassin_list_modern.html'
    else:
        template_name = 'suivie_bassin/list.html'
    
    return render(request, template_name, context)

@login_required
def suivie_bassin_create(request):
    """
    Vue pour créer un nouveau suivi de bassin avec formulaire en étapes
    """
    if request.method == 'POST':
        # Traitement du formulaire
        bassin_poisson_id = request.POST.get('bassin_poisson')
        temp = request.POST.get('temp')
        ph = request.POST.get('ph')
        oxygene = request.POST.get('oxygene')
        poids_reel = request.POST.get('poids_reel')
        observations = request.POST.get('observations')
        
        
        if bassin_poisson_id and temp and ph and oxygene:
            bassin_poisson = get_object_or_404(BassinPoisson, id=bassin_poisson_id)
            
            # Calcul du poids estimé basé sur la croissance
            lot_poisson = bassin_poisson.id_lot_poisson
            poisson = lot_poisson.id_poisson
            jours_ecoules = (timezone.now().date() - lot_poisson.date_creation).days
            poids_estime = lot_poisson.poids_unitaire_initial + (jours_ecoules * poisson.croissance_moyenne_journaliere)
            
            # Récupération du nombre de morts
            nombre_mort = request.POST.get('nombre_mort', 0)
            
            suivie = SuivieBassin.objects.create(
                id_bassin_poisson=bassin_poisson,
                temp=temp,
                ph=ph,
                oxygene=oxygene,
                date=timezone.now().date(),
                poids_unitaire_reel=poids_reel if poids_reel else None,
                poids_unitaire_estime=poids_estime,
                nombre_mort=nombre_mort,
                id_employe=request.user.employe if hasattr(request.user, 'employe') else None
            )

            # Correction : Mise à jour du poids unitaire actuel du lot si un poids réel est renseigné
            if poids_reel:
                lot_poisson.poids_unitaire_actuel = poids_reel
                lot_poisson.save()
            
            # Vérification des alertes
            alertes = []
            if Decimal(temp) < poisson.temp_min or Decimal(temp) > poisson.temp_max:
                alertes.append(f"Température hors normes: {temp}°C (norme: {poisson.temp_min}-{poisson.temp_max}°C)")
            if Decimal(ph) < poisson.ph_min or Decimal(ph) > poisson.ph_max:
                alertes.append(f"pH hors normes: {ph} (norme: {poisson.ph_min}-{poisson.ph_max})")
            if Decimal(oxygene) < poisson.oxy_min:
                alertes.append(f"Oxygène critique: {oxygene} mg/L (minimum: {poisson.oxy_min} mg/L)")
            
            # Alerte mortalité élevée
            if Decimal(nombre_mort) > 0:
                taux_mortalite = (Decimal(nombre_mort) / lot_poisson.quantite_actuelle) * 100 if lot_poisson.quantite_actuelle > 0 else 0
                if taux_mortalite > 10:
                    alertes.append(f"⚠️ MORTALITÉ ÉLEVÉE: {nombre_mort} morts ({taux_mortalite:.1f}%) - Vérification urgente requise!")
                elif taux_mortalite > 5:
                    alertes.append(f"⚠️ MORTALITÉ MODÉRÉE: {nombre_mort} morts ({taux_mortalite:.1f}%) - Surveillance renforcée recommandée")
            
            return JsonResponse({
                'success': True,
                'message': 'Mesure enregistrée avec succès',
                'alertes': alertes
            })
        
        return JsonResponse({'success': False, 'message': 'Données manquantes'})
    
    # GET: Affichage du formulaire
    bassins_actifs = BassinPoisson.objects.filter(
        statut='actif'
    ).select_related(
        'id_bassin',
        'id_lot_poisson__id_poisson'
    )
    
    context = {
        'bassins_actifs': bassins_actifs
    }
    
    # Utiliser le template moderne pour les utilisateurs
    if request.user.role == 'utilisateur':
        template_name = 'utilisateur/suivie_bassin_create_modern.html'
    else:
        template_name = 'suivie_bassin/create.html'
    
    return render(request, template_name, context)

@login_required
def suivie_bassin_update(request, id):
    """
    Vue pour modifier un suivi de bassin existant
    """
    suivie = get_object_or_404(SuivieBassin, id=id)
    
    if request.method == 'POST':
        ancien_nombre_mort = suivie.nombre_mort
        nouveau_nombre_mort = Decimal(request.POST.get('nombre_mort', 0))
        
        suivie.temp = request.POST.get('temp')
        suivie.ph = request.POST.get('ph')
        suivie.oxygene = request.POST.get('oxygene')
        suivie.poids_unitaire_reel = request.POST.get('poids_reel')
        suivie.nombre_mort = nouveau_nombre_mort
        suivie.save()
        
        # Ajuster la quantité actuelle si le nombre de morts a changé
        if nouveau_nombre_mort != ancien_nombre_mort:
            lot_poisson = suivie.id_bassin_poisson.id_lot_poisson
            difference = nouveau_nombre_mort - ancien_nombre_mort
            lot_poisson.quantite_actuelle = max(0, lot_poisson.quantite_actuelle - difference)
            lot_poisson.save()
        
        return redirect('suiviebassin_list')
    
    context = {
        'suivie': suivie
    }
    
    return render(request, 'suivie_bassin/update.html', context)

@login_required
def suivie_bassin_delete(request, id):
    """
    Vue pour supprimer un suivi de bassin
    """
    suivie = get_object_or_404(SuivieBassin, id=id)
    
    if request.method == 'POST':
        suivie.delete()
        return redirect('suiviebassin_list')
    
    context = {
        'suivie': suivie
    }
    
    return render(request, 'suivie_bassin/delete.html', context)

@login_required
def suivie_bassin_export_csv(request):
    """
    Export des données de suivi en CSV
    """
    # Récupération des mêmes filtres que la liste
    bassin_id = request.GET.get('bassin')
    periode = request.GET.get('periode', '7jours')
    espece_id = request.GET.get('espece')
    
    queryset = SuivieBassin.objects.select_related(
        'id_bassin_poisson__id_bassin',
        'id_bassin_poisson__id_lot_poisson__id_poisson',
        'id_employe'
    ).order_by('-date', '-id')
    
    # Application des mêmes filtres
    if bassin_id:
        queryset = queryset.filter(id_bassin_poisson__id_bassin_id=bassin_id)
    if espece_id:
        queryset = queryset.filter(id_bassin_poisson__id_lot_poisson__id_poisson_id=espece_id)
    
    # Création du CSV
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="suivie_bassins_{timezone.now().strftime("%Y%m%d")}.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Date', 'Bassin', 'Espèce', 'Température (°C)', 'pH', 'Oxygène (mg/L)',
        'Poids estimé (g)', 'Poids réel (g)', 'Nombre morts', 'Employé', 'Statut'
    ])
    
    for suivie in queryset:
        poisson = suivie.id_bassin_poisson.id_lot_poisson.id_poisson
        statut = "Normal"
        
        # Détermination du statut
        if (suivie.temp < poisson.temp_min or suivie.temp > poisson.temp_max or
            suivie.ph < poisson.ph_min or suivie.ph > poisson.ph_max or
            suivie.oxygene < poisson.oxy_min):
            statut = "Hors normes"
        
        writer.writerow([
            suivie.date,
            suivie.id_bassin_poisson.id_bassin.id,
            poisson.nom_commun,
            suivie.temp,
            suivie.ph,
            suivie.oxygene,
            suivie.poids_unitaire_estime,
            suivie.poids_unitaire_reel or '',
            suivie.nombre_mort,
            suivie.id_employe.nom if suivie.id_employe else '',
            statut
        ])
    
    return response

@login_required
def suivie_bassin_dashboard(request):
    """
    Tableau de bord avec graphiques et statistiques
    """
    # Statistiques générales
    today = timezone.now().date()
    semaine = today - timedelta(days=7)
    
    stats = {
        'total_bassins': BassinPoisson.objects.filter(statut='actif').count(),
        'mesures_aujourdhui': SuivieBassin.objects.filter(date=today).count(),
        'mesures_semaine': SuivieBassin.objects.filter(date__gte=semaine).count(),
        'alertes_actives': 0
    }
    
    # Dernières mesures par bassin
    derniere_mesures = []
    bassins_actifs = BassinPoisson.objects.filter(statut='actif')
    
    for bassin_poisson in bassins_actifs:
        derniere_mesure = SuivieBassin.objects.filter(
            id_bassin_poisson=bassin_poisson
        ).order_by('-date', '-id').first()
        
        if derniere_mesure:
            poisson = bassin_poisson.id_lot_poisson.id_poisson
            statut = "normal"
            
            # Vérification des alertes
            if (derniere_mesure.temp < poisson.temp_min or derniere_mesure.temp > poisson.temp_max or
                derniere_mesure.ph < poisson.ph_min or derniere_mesure.ph > poisson.ph_max or
                derniere_mesure.oxygene < poisson.oxy_min):
                statut = "alerte"
                stats['alertes_actives'] += 1
            
            derniere_mesures.append({
                'bassin': bassin_poisson.id_bassin,
                'poisson': poisson,
                'mesure': derniere_mesure,
                'statut': statut
            })
    
    context = {
        'stats': stats,
        'derniere_mesures': derniere_mesures,
        'bassins_actifs': bassins_actifs
    }
    
    return render(request, 'suivie_bassin/dashboard.html', context)

@login_required
def suivie_bassin_api_data(request):
    """
    API pour récupérer les données de suivi en JSON (pour graphiques)
    """
    bassin_id = request.GET.get('bassin')
    periode = request.GET.get('periode', '7jours')
    date_debut = request.GET.get('date_debut')
    date_fin = request.GET.get('date_fin')
    
    queryset = SuivieBassin.objects.select_related(
        'id_bassin_poisson__id_bassin',
        'id_bassin_poisson__id_lot_poisson__id_poisson'
    ).order_by('date')
    
    if bassin_id:
        queryset = queryset.filter(id_bassin_poisson__id_bassin_id=bassin_id)
    
    # Filtre par période
    today = timezone.now().date()
    if periode == '7jours':
        queryset = queryset.filter(date__gte=today - timedelta(days=7))
    elif periode == 'mois':
        queryset = queryset.filter(date__gte=today - timedelta(days=30))
    
    # Filtres de date supplémentaires
    if date_debut:
        queryset = queryset.filter(date__gte=date_debut)
    if date_fin:
        queryset = queryset.filter(date__lte=date_fin)
    
    data = {
        'labels': [],
        'temperature': [],
        'ph': [],
        'oxygene': []
    }
    
    for suivie in queryset:
        data['labels'].append(suivie.date.strftime('%d/%m'))
        data['temperature'].append(float(suivie.temp))
        data['ph'].append(float(suivie.ph))
        data['oxygene'].append(float(suivie.oxygene))
    
    return JsonResponse(data)

def bassin_quantite_api(request, bassin_poisson_id):
    """API pour récupérer la quantité actuelle d'un bassin et les données pour le calcul du poids estimé"""
    try:
        bassin_poisson = BassinPoisson.objects.get(id=bassin_poisson_id)
        lot_poisson = bassin_poisson.id_lot_poisson
        poisson = lot_poisson.id_poisson
        
        # Calcul des jours écoulés
        jours_ecoules = (timezone.now().date() - lot_poisson.date_creation).days
        
        return JsonResponse({
            'quantite_actuelle': lot_poisson.quantite_actuelle,
            'quantite_initiale': lot_poisson.quantite_initiale,
            'poids_unitaire_initial': float(lot_poisson.poids_unitaire_initial),
            'croissance_moyenne_journaliere': float(poisson.croissance_moyenne_journaliere),
            'jours_ecoules': jours_ecoules
        })
    except BassinPoisson.DoesNotExist:
        return JsonResponse({'error': 'Bassin non trouvé'}, status=404) 