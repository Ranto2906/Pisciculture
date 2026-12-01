from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models
from django.db.models import Q, Sum, Count, F
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta
import json
import csv
from io import StringIO

from ..models import (
    StockPoisson, BassinPoisson, Bassin, Poisson, 
    LotPoisson, TypeBassin, VenteDetail
)

@login_required
def stock_poisson_list(request):
    """
    Vue pour afficher la liste des stocks de poissons avec filtres et FIFO
    """
    # Récupération des paramètres de filtrage
    espece_id = request.GET.get('espece')
    bassin_id = request.GET.get('bassin')
    statut = request.GET.get('statut')
    anciennete = request.GET.get('anciennete')
    
    # Base query avec FIFO
    queryset = StockPoisson.objects.select_related(
        'id_bassin_poisson__id_bassin',
        'id_bassin_poisson__id_lot_poisson__id_poisson',
        'id_bassin_poisson__id_bassin__id_type'
    ).order_by('date_stockage')  # FIFO
    
    # Filtres
    if espece_id:
        queryset = queryset.filter(id_bassin_poisson__id_lot_poisson__id_poisson_id=espece_id)
    
    if bassin_id:
        queryset = queryset.filter(id_bassin_poisson__id_bassin_id=bassin_id)
    
    if statut:
        if statut == 'disponible':
            queryset = queryset.filter(id__in=[s.id for s in queryset if s.calculer_statut() == 'disponible'])
        elif statut == 'partiellement_vendu':
            queryset = queryset.filter(id__in=[s.id for s in queryset if s.calculer_statut() == 'partiellement_vendu'])
        elif statut == 'epuise':
            queryset = queryset.filter(id__in=[s.id for s in queryset if s.calculer_statut() == 'epuise'])
    
    # Filtre par ancienneté
    if anciennete:
        today = timezone.now().date()
        if anciennete == 'recent':
            queryset = queryset.filter(date_stockage__gte=today - timedelta(days=7))
        elif anciennete == 'ancien':
            queryset = queryset.filter(date_stockage__lt=today - timedelta(days=30))
        elif anciennete == 'critique':
            queryset = queryset.filter(date_stockage__lt=today - timedelta(days=60))
    
    # Données pour les filtres
    especes = Poisson.objects.all()
    bassins = Bassin.objects.all()
    
    # Statistiques
    stats = {
        'total_stocks': queryset.count(),
        'stock_total_kg': queryset.aggregate(total=Sum('poids_total'))['total'] or 0,
        'stocks_disponibles': len([s for s in queryset if s.calculer_statut() == 'disponible']),
        'stocks_anciens': len([s for s in queryset if s.calculer_anciennete() > 30]),
        'anciennete_moyenne': sum([s.calculer_anciennete() for s in queryset]) / len(queryset) if queryset.count() > 0 else 0
    }
    
    # Alertes
    alertes = []
    stocks_anciens = [s for s in queryset if s.calculer_anciennete() > 30]
    if stocks_anciens:
        alertes.append(f"⚠️ {len(stocks_anciens)} stocks anciens (>30 jours) - Rotation recommandée")
    
    stocks_critiques = [s for s in queryset if s.calculer_poids_restant() < 5]
    if stocks_critiques:
        alertes.append(f"🔴 {len(stocks_critiques)} stocks critiques (<5kg) - Réapprovisionnement urgent")
    
    context = {
        'stocks': queryset,
        'especes': especes,
        'bassins': bassins,
        'stats': stats,
        'alertes': alertes,
        'filtres': {
            'espece_id': espece_id,
            'bassin_id': bassin_id,
            'statut': statut,
            'anciennete': anciennete
        }
    }
    
    return render(request, 'stock_poisson/list.html', context)

@login_required
def stock_poisson_create(request):
    """
    Vue pour créer un nouveau stock de poissons
    """
    if request.method == 'POST':
        try:
            bassin_poisson_id = request.POST.get('bassin_poisson')
            poids_total = request.POST.get('poids_total')
            date_stockage = request.POST.get('date_stockage')
            taux_mortalite = request.POST.get('taux_mortalite')
            
            if not all([bassin_poisson_id, poids_total, date_stockage]):
                return JsonResponse({'success': False, 'message': 'Tous les champs sont requis'})
            
            bassin_poisson = get_object_or_404(BassinPoisson, id=bassin_poisson_id)
            
            # Validation du poids disponible
            poids_disponible = bassin_poisson.calculer_poids_disponible()
            if float(poids_total) > poids_disponible:
                return JsonResponse({
                    'success': False, 
                    'message': f'Poids demandé ({poids_total}kg) supérieur au disponible ({poids_disponible}kg)'
                })
            
            # Calcul automatique du taux de mortalité si non fourni
            if not taux_mortalite:
                lot_poisson = bassin_poisson.id_lot_poisson
                if lot_poisson.quantite_initiale > 0:
                    taux_mortalite = ((lot_poisson.quantite_initiale - lot_poisson.quantite_actuelle) / lot_poisson.quantite_initiale) * 100
                else:
                    taux_mortalite = 0
            
            # Création du stock
            stock = StockPoisson.objects.create(
                id_bassin_poisson=bassin_poisson,
                poids_total=poids_total,
                date_stockage=date_stockage,
                taux_mortalite_final=taux_mortalite
            )
            
            # Mise à jour du statut du bassin
            bassin_poisson.mettre_a_jour_statut()
            
            return JsonResponse({
                'success': True,
                'message': 'Stock créé avec succès',
                'stock_id': stock.id
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    # GET: Affichage du formulaire
    bassins_disponibles = BassinPoisson.objects.filter(
        statut__in=['actif', 'partiellement_vendu']
    ).select_related(
        'id_bassin',
        'id_lot_poisson__id_poisson'
    )
    
    # Filtrer les bassins avec du poids disponible
    bassins_valides = []
    for bp in bassins_disponibles:
        poids_disponible = bp.calculer_poids_disponible()
        if poids_disponible > 0:
            bp.poids_disponible = poids_disponible
            bassins_valides.append(bp)
    
    context = {
        'bassins_disponibles': bassins_valides
    }
    
    return render(request, 'stock_poisson/create.html', context)

@login_required
def stock_poisson_update(request, id):
    """
    Vue pour modifier un stock de poissons existant
    """
    stock = get_object_or_404(StockPoisson, id=id)
    
    if request.method == 'POST':
        try:
            poids_total = request.POST.get('poids_total')
            date_stockage = request.POST.get('date_stockage')
            taux_mortalite = request.POST.get('taux_mortalite')
            
            # Vérifier les ventes existantes
            poids_vendu = VenteDetail.objects.filter(id_stock_poisson=stock).aggregate(
                total=Sum('poids_utilise')
            )['total'] or 0
            
            if float(poids_total) < poids_vendu:
                return JsonResponse({
                    'success': False,
                    'message': f'Impossible de réduire en dessous du poids vendu ({poids_vendu}kg)'
                })
            
            # Mise à jour
            stock.poids_total = poids_total
            stock.date_stockage = date_stockage
            stock.taux_mortalite_final = taux_mortalite
            stock.save()
            
            # Mise à jour du statut du bassin
            stock.id_bassin_poisson.mettre_a_jour_statut()
            
            return JsonResponse({'success': True, 'message': 'Stock mis à jour avec succès'})
            
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    # Calculer le poids vendu pour l'affichage
    poids_vendu = VenteDetail.objects.filter(id_stock_poisson=stock).aggregate(
        total=Sum('poids_utilise')
    )['total'] or 0
    
    context = {
        'stock': stock,
        'poids_vendu': poids_vendu
    }
    
    return render(request, 'stock_poisson/update.html', context)

@login_required
def stock_poisson_delete(request, id):
    """
    Vue pour supprimer un stock de poissons
    """
    stock = get_object_or_404(StockPoisson, id=id)
    
    if request.method == 'POST':
        try:
            # Vérifier les ventes existantes
            ventes = VenteDetail.objects.filter(id_stock_poisson=stock)
            if ventes.exists():
                return JsonResponse({
                    'success': False,
                    'message': 'Impossible de supprimer: ventes existantes'
                })
            
            # Supprimer le stock
            bassin_poisson = stock.id_bassin_poisson
            stock.delete()
            
            # Mettre à jour le statut du bassin
            bassin_poisson.mettre_a_jour_statut()
            
            return JsonResponse({'success': True, 'message': 'Stock supprimé avec succès'})
            
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    # Vérifier les ventes pour l'affichage
    ventes = VenteDetail.objects.filter(id_stock_poisson=stock)
    
    context = {
        'stock': stock,
        'ventes_existantes': ventes.exists(),
        'nombre_ventes': ventes.count()
    }
    
    return render(request, 'stock_poisson/delete.html', context)

@login_required
def stock_poisson_dashboard(request):
    """
    Vue pour le tableau de bord des stocks
    """
    # Statistiques générales
    stocks = StockPoisson.objects.select_related(
        'id_bassin_poisson__id_lot_poisson__id_poisson'
    )
    
    stats = {
        'total_stocks': stocks.count(),
        'stock_total_kg': stocks.aggregate(total=Sum('poids_total'))['total'] or 0,
        'stocks_disponibles': len([s for s in stocks if s.calculer_statut() == 'disponible']),
        'stocks_partiellement_vendus': len([s for s in stocks if s.calculer_statut() == 'partiellement_vendu']),
        'stocks_epuises': len([s for s in stocks if s.calculer_statut() == 'epuise']),
        'anciennete_moyenne': sum([s.calculer_anciennete() for s in stocks]) / len(stocks) if stocks.count() > 0 else 0
    }
    
    # Stocks par espèce
    stocks_par_espece = {}
    for stock in stocks:
        espece = stock.id_bassin_poisson.id_lot_poisson.id_poisson.nom_commun
        if espece not in stocks_par_espece:
            stocks_par_espece[espece] = {
                'nombre': 0,
                'poids_total': 0,
                'poids_restant': 0
            }
        stocks_par_espece[espece]['nombre'] += 1
        stocks_par_espece[espece]['poids_total'] += float(stock.poids_total)
        stocks_par_espece[espece]['poids_restant'] += float(stock.calculer_poids_restant())
    
    # Alertes
    alertes = []
    stocks_anciens = [s for s in stocks if s.calculer_anciennete() > 30]
    if stocks_anciens:
        alertes.append(f"⚠️ {len(stocks_anciens)} stocks anciens (>30 jours)")
    
    stocks_critiques = [s for s in stocks if s.calculer_poids_restant() < 5]
    if stocks_critiques:
        alertes.append(f"🔴 {len(stocks_critiques)} stocks critiques (<5kg)")
    
    context = {
        'stats': stats,
        'stocks_par_espece': stocks_par_espece,
        'alertes': alertes,
        'stocks_recents': stocks.filter(date_stockage__gte=timezone.now().date() - timedelta(days=7)),
        'stocks_anciens': stocks_anciens
    }
    
    return render(request, 'stock_poisson/dashboard.html', context)

@login_required
def stock_poisson_export_csv(request):
    """
    Export CSV des stocks de poissons
    """
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="stocks_poissons.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'ID', 'Espèce', 'Bassin Origine', 'Poids Total (kg)', 
        'Poids Restant (kg)', 'Date Stockage', 'Taux Mortalité (%)',
        'Statut', 'Ancienneté (jours)'
    ])
    
    stocks = StockPoisson.objects.select_related(
        'id_bassin_poisson__id_bassin',
        'id_bassin_poisson__id_lot_poisson__id_poisson'
    ).order_by('date_stockage')
    
    for stock in stocks:
        writer.writerow([
            stock.id,
            stock.id_bassin_poisson.id_lot_poisson.id_poisson.nom_commun,
            stock.id_bassin_poisson.id_bassin.id,
            stock.poids_total,
            stock.calculer_poids_restant(),
            stock.date_stockage,
            stock.taux_mortalite_final,
            stock.calculer_statut(),
            stock.calculer_anciennete()
        ])
    
    return response 