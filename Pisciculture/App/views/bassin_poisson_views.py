from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db import transaction
from django.utils import timezone

from ..forms.bassin_poisson_form import BassinPoissonForm
from ..models.bassin_poisson import BassinPoisson
from ..models.lot_poisson import LotPoisson
from ..models.bassin import Bassin
from ..models.poisson import Poisson
from ..services.Poisson_service import AchatPoissonService

@login_required
def bassin_poisson_list(request):
    """Liste des associations Bassin-Poisson avec filtres"""
    bassins_poissons = BassinPoisson.objects.select_related(
        'id_lot_poisson__id_poisson',
        'id_bassin__id_type'
    ).order_by('-date_debut')
    
    # Filtres
    statut = request.GET.get('statut')
    if statut:
        bassins_poissons = bassins_poissons.filter(statut=statut)
    
    bassin_id = request.GET.get('bassin')
    if bassin_id:
        bassins_poissons = bassins_poissons.filter(id_bassin_id=bassin_id)
    
    espece_id = request.GET.get('espece')
    if espece_id:
        bassins_poissons = bassins_poissons.filter(id_lot_poisson__id_poisson_id=espece_id)
    
    # Statistiques
    stats = {
        'total': bassins_poissons.count(),
        'actifs': bassins_poissons.filter(statut='actif', date_fin__isnull=True).count(),
        'transferes': bassins_poissons.filter(statut='transferer').count(),
        'vendus': bassins_poissons.filter(statut='vendu').count(),
    }
    
    context = {
        'bassins_poissons': bassins_poissons,
        'stats': stats
    }
    
    return render(request, 'bassin_poisson/list.html', context)

@login_required
def bassin_poisson_create(request):
    """Création d'une nouvelle association Bassin-Poisson (assignation ou transfert)"""
    if request.method == 'POST':
        form = BassinPoissonForm(request.POST)
        if form.is_valid():
            type_operation = form.cleaned_data['type_operation']
            
            try:
                with transaction.atomic():
                    if type_operation == 'transfert':
                        # Pour un transfert, on ferme l'ancienne association et crée une nouvelle
                        lot_poisson = form.cleaned_data['id_lot_poisson']
                        ancienne_association = BassinPoisson.objects.filter(
                            id_lot_poisson=lot_poisson,
                            date_fin__isnull=True
                        ).first()
                        
                        if ancienne_association:
                            # Fermer l'ancienne association
                            ancienne_association.date_fin = form.cleaned_data['date_debut']
                            ancienne_association.statut = 'transferer'
                            ancienne_association.save()
                            
                            # Créer la nouvelle association
                            nouvelle_association = form.save(commit=False)
                            nouvelle_association.save()
                            
                            messages.success(request, 
                                f"Transfert effectué avec succès ! "
                                f"Le lot a été transféré du bassin {ancienne_association.id_bassin.id} "
                                f"vers le bassin {nouvelle_association.id_bassin.id}")
                        else:
                            messages.error(request, "Aucune association active trouvée pour ce lot.")
                            return render(request, 'bassin_poisson/form.html', 
                                        {'form': form, 'model_name': 'bassinpoisson'})
                    else:
                        # Pour une assignation, créer une nouvelle association
                        nouvelle_association = form.save(commit=False)
                        nouvelle_association.save()
                        
                        messages.success(request, 
                            f"Assignation effectuée avec succès ! "
                            f"Le lot a été assigné au bassin {nouvelle_association.id_bassin.id}")
                    
                    # Rediriger vers la liste
                    return redirect('bassinpoisson_list')
                    
            except Exception as e:
                messages.error(request, f"Erreur lors de l'opération : {str(e)}")
        else:
            messages.error(request, "Veuillez corriger les erreurs dans le formulaire.")
    else:
        form = BassinPoissonForm()
    
    return render(request, 'bassin_poisson/form.html', {'form': form, 'model_name': 'bassinpoisson'})

@login_required
def bassin_poisson_update(request, id):
    """Mise à jour d'une association Bassin-Poisson"""
    instance = get_object_or_404(BassinPoisson, id=id)
    
    if request.method == 'POST':
        form = BassinPoissonForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Association Bassin-Poisson mise à jour avec succès !")
            return redirect('bassinpoisson_list')
    else:
        form = BassinPoissonForm(instance=instance)
    
    return render(request, 'bassin_poisson/form.html', 
                 {'form': form, 'object': instance, 'model_name': 'bassinpoisson'})

@login_required
def bassin_poisson_delete(request, id):
    """Suppression d'une association Bassin-Poisson"""
    instance = get_object_or_404(BassinPoisson, id=id)
    
    if request.method == 'POST':
        instance.delete()
        messages.success(request, "Association Bassin-Poisson supprimée avec succès !")
        return redirect('bassinpoisson_list')
    
    return render(request, 'bassin_poisson/delete.html', {'object': instance})

@login_required
def bassin_suggest(request):
    """API pour suggérer des bassins pour un lot"""
    if request.method == 'GET':
        lot_id = request.GET.get('lot_id')
        mode = request.GET.get('mode', 'single')
        
        if not lot_id:
            return JsonResponse({'error': 'Lot ID manquant'}, status=400)

        try:
            suggestions = AchatPoissonService.suggest_bassins(lot_id, mode)
            
            # Convertir les valeurs pour éviter les problèmes JSON
            for suggestion in suggestions:
                if suggestion.get('score') == float('inf'):
                    suggestion['score'] = 999999.0
                if suggestion.get('espace_restant') == float('inf'):
                    suggestion['espace_restant'] = None
            
            return JsonResponse({'suggestions': suggestions})
        except LotPoisson.DoesNotExist:
            return JsonResponse({'error': 'Lot de poissons non trouvé'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

@login_required
def get_lots_by_operation(request):
    """API pour récupérer les lots selon le type d'opération"""
    if request.method == 'GET':
        type_operation = request.GET.get('type_operation', 'assignation')
        
        try:
            if type_operation == 'assignation':
                # Lots non assignés (pas encore dans un bassin)
                # Utiliser une sous-requête pour éviter les doublons
                lots_associes = BassinPoisson.objects.filter(
                    statut='actif',
                    date_fin__isnull=True
                ).values_list('id_lot_poisson', flat=True)
                
                lots = LotPoisson.objects.exclude(
                    id__in=lots_associes
                ).select_related('id_poisson').order_by('date_creation')
                
            else:
                # Lots déjà assignés (pour transfert) - avec association active
                lots_associes = BassinPoisson.objects.filter(
                    statut='actif',
                    date_fin__isnull=True
                ).values_list('id_lot_poisson', flat=True)
                
                lots = LotPoisson.objects.filter(
                    id__in=lots_associes
                ).select_related('id_poisson').order_by('date_creation')
            
            lots_data = []
            for lot in lots:
                # Pour les transferts, ajouter des informations sur le bassin actuel
                bassin_actuel = None
                if type_operation == 'transfert':
                    try:
                        association_actuelle = BassinPoisson.objects.filter(
                            id_lot_poisson=lot,
                            statut='actif',
                            date_fin__isnull=True
                        ).first()
                        if association_actuelle:
                            bassin_actuel = association_actuelle.id_bassin
                    except:
                        pass
                
                label = f"{lot.id_poisson.nom_commun} - {lot.quantite_initiale} poissons - {lot.date_creation.strftime('%d/%m/%Y')}"
                if bassin_actuel:
                    label += f" (Actuellement dans Bassin {bassin_actuel.id})"
                
                lots_data.append({
                    'id': lot.id,
                    'label': label,
                    'bassin_actuel': bassin_actuel.id if bassin_actuel else None
                })
            
            return JsonResponse({'lots': lots_data})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

@login_required
def bassin_poisson_detail(request, id):
    """Détail d'une association Bassin-Poisson avec historique"""
    instance = get_object_or_404(BassinPoisson, id=id)
    
    # Récupérer l'historique complet du lot
    historique = BassinPoisson.objects.filter(
        id_lot_poisson=instance.id_lot_poisson
    ).order_by('date_debut')
    
    context = {
        'bassin_poisson': instance,
        'historique': historique
    }
    
    return render(request, 'bassin_poisson/detail.html', context)

# APIs pour les filtres
@login_required
def api_bassins(request):
    """API pour récupérer la liste des bassins avec filtrage"""
    if request.method == 'GET':
        try:
            type_operation = request.GET.get('type_operation', 'assignation')
            lot_id = request.GET.get('lot_id')
            
            # Récupérer tous les bassins
            bassins = Bassin.objects.select_related('id_type').all()
            
            # Filtrer selon le type d'opération
            if type_operation == 'assignation':
                # Pour l'assignation : exclure les bassins occupés
                bassins_occupes = BassinPoisson.objects.filter(
                    statut='actif',
                    date_fin__isnull=True
                ).values_list('id_bassin', flat=True)
                
                bassins = bassins.exclude(id__in=bassins_occupes)
                
            elif type_operation == 'transfert' and lot_id:
                # Pour le transfert : inclure tous les bassins disponibles + le bassin actuel du lot
                bassins_occupes = BassinPoisson.objects.filter(
                    statut='actif',
                    date_fin__isnull=True
                ).values_list('id_bassin', flat=True)
                
                # Récupérer le bassin actuel du lot
                bassin_actuel = BassinPoisson.objects.filter(
                    id_lot_poisson=lot_id,
                    statut='actif',
                    date_fin__isnull=True
                ).values_list('id_bassin', flat=True).first()
                
                # Créer la liste des bassins disponibles
                bassins_disponibles = []
                
                # Ajouter tous les bassins non occupés
                for bassin in Bassin.objects.all():
                    if bassin.id not in bassins_occupes:
                        bassins_disponibles.append(bassin.id)
                
                # Ajouter le bassin actuel du lot (s'il existe)
                if bassin_actuel:
                    bassins_disponibles.append(bassin_actuel)
                
                bassins = bassins.filter(id__in=bassins_disponibles)
            
            bassins_data = []
            for bassin in bassins:
                # Vérifier si le bassin est occupé
                is_occupied = BassinPoisson.objects.filter(
                    id_bassin=bassin,
                    statut='actif',
                    date_fin__isnull=True
                ).exists()
                
                # Pour le transfert, vérifier si c'est le bassin actuel du lot
                is_current_bassin = False
                if type_operation == 'transfert' and lot_id:
                    current_association = BassinPoisson.objects.filter(
                        id_lot_poisson=lot_id,
                        id_bassin=bassin,
                        statut='actif',
                        date_fin__isnull=True
                    ).first()
                    is_current_bassin = current_association is not None
                
                bassins_data.append({
                    'id': bassin.id,
                    'capacite': float(bassin.capacite),
                    'type': bassin.id_type.libelle,
                    'is_occupied': is_occupied,
                    'is_current_bassin': is_current_bassin
                })
            
            return JsonResponse({'bassins': bassins_data})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

@login_required
def api_poissons(request):
    """API pour récupérer la liste des poissons"""
    if request.method == 'GET':
        try:
            poissons = Poisson.objects.all()
            poissons_data = []
            for poisson in poissons:
                poissons_data.append({
                    'id': poisson.id,
                    'nom_commun': poisson.nom_commun,
                    'nom_scientifique': poisson.nom_scientifique
                })
            
            return JsonResponse({'poissons': poissons_data})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405) 