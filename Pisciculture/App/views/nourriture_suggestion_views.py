from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q

from ..services.nourriture_suggestion_service import NourritureSuggestionService
from ..models.bassin_poisson import BassinPoisson
from ..models.aliment import Aliment
from ..models.poisson_aliment import PoissonAliment

@login_required
def suggestion_nourriture_dashboard(request):
    """
    Dashboard principal pour les suggestions de nourriture
    """
    try:
        # Récupérer tous les bassins actifs
        bassins_actifs = BassinPoisson.objects.filter(
            statut='actif',
            date_fin__isnull=True
        ).select_related(
            'id_bassin', 'id_lot_poisson', 'id_lot_poisson__id_poisson'
        )
        
        suggestions = []
        alertes_critiques = []
        
        for bassin_poisson in bassins_actifs:
            try:
                suggestion = NourritureSuggestionService.get_suggestion_nourriture(bassin_poisson.id)
                suggestions.append(suggestion)
                
                # Collecter les alertes critiques
                for alerte in suggestion['alertes']:
                    if alerte['niveau'] == 'critique':
                        alertes_critiques.append({
                            'bassin_id': suggestion['bassin_info']['bassin_id'],
                            'message': alerte['message'],
                            'type': alerte['type']
                        })
                        
            except Exception as e:
                messages.error(request, f"Erreur pour le bassin {bassin_poisson.id}: {str(e)}")
                continue
        
        context = {
            'suggestions': suggestions,
            'alertes_critiques': alertes_critiques,
            'total_bassins': len(suggestions),
            'bassins_avec_alertes': len([s for s in suggestions if s['alertes']]),
            'bassins_sans_aliments': len([s for s in suggestions if not s['recommandations']])
        }
        
        return render(request, 'nourriture_suggestion/dashboard.html', context)
        
    except Exception as e:
        messages.error(request, f"Erreur lors du chargement du dashboard: {str(e)}")
        return redirect('admin_dashboard')

@login_required
def suggestion_nourriture_bassin(request, bassin_poisson_id):
    """
    Suggestion détaillée pour un bassin spécifique
    """
    try:
        suggestion = NourritureSuggestionService.get_suggestion_nourriture(bassin_poisson_id)
        
        context = {
            'suggestion': suggestion,
            'bassin_poisson_id': bassin_poisson_id
        }
        
        return render(request, 'nourriture_suggestion/bassin_detail.html', context)
        
    except ValueError as e:
        messages.error(request, str(e))
        return redirect('suggestion_nourriture_dashboard')
    except Exception as e:
        messages.error(request, f"Erreur lors de la génération de la suggestion: {str(e)}")
        return redirect('suggestion_nourriture_dashboard')

@login_required
def suggestion_nourriture_api(request, bassin_poisson_id):
    """
    API pour récupérer les suggestions de nourriture en JSON
    """
    try:
        suggestion = NourritureSuggestionService.get_suggestion_nourriture(bassin_poisson_id)
        return JsonResponse(suggestion)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@login_required
def suggestion_nourriture_tous_bassins_api(request):
    """
    API pour récupérer les suggestions pour tous les bassins
    """
    try:
        suggestions = NourritureSuggestionService.get_suggestions_pour_tous_bassins()
        return JsonResponse({'suggestions': suggestions})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@login_required
def aliments_compatibles_api(request, poisson_id):
    """
    API pour récupérer les aliments compatibles avec une espèce de poisson
    """
    try:
        associations = PoissonAliment.objects.filter(
            id_poisson_id=poisson_id
        ).select_related('id_aliment', 'id_type')
        
        aliments = []
        for assoc in associations:
            # Vérifier le stock
            stock_info = NourritureSuggestionService._get_stock_aliment(assoc.id_aliment.id)
            
            aliments.append({
                'id': assoc.id_aliment.id,
                'nom': assoc.id_aliment.libelle,
                'type': assoc.id_type.libelle,
                'stock_disponible': stock_info['stock_total'],
                'seuil_alerte': stock_info['seuil_kg'],
                'en_rupture': stock_info['stock_total'] < stock_info['seuil_kg']
            })
        
        return JsonResponse({'aliments': aliments})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@login_required
def suggestion_nourriture_rapide(request):
    """
    Vue pour une suggestion rapide de nourriture
    """
    if request.method == 'POST':
        bassin_poisson_id = request.POST.get('bassin_poisson_id')
        if bassin_poisson_id:
            try:
                suggestion = NourritureSuggestionService.get_suggestion_nourriture(bassin_poisson_id)
                
                # Créer un résumé pour l'affichage
                resume = {
                    'bassin_id': suggestion['bassin_info']['bassin_id'],
                    'poisson': suggestion['bassin_info']['poisson'],
                    'quantite_poissons': suggestion['bassin_info']['quantite_actuelle'],
                    'besoin_quotidien': suggestion['besoins_alimentaires']['besoin_quotidien_kg'],
                    'frequence': suggestion['besoins_alimentaires']['frequence_alimentation'],
                    'recommandations': suggestion['recommandations'][:3],  # Top 3
                    'alertes': suggestion['alertes']
                }
                
                return JsonResponse({'success': True, 'suggestion': resume})
                
            except Exception as e:
                return JsonResponse({'success': False, 'error': str(e)})
    
    # GET: Afficher le formulaire
    bassins_actifs = BassinPoisson.objects.filter(
        statut='actif',
        date_fin__isnull=True
    ).select_related(
        'id_bassin', 'id_lot_poisson', 'id_lot_poisson__id_poisson'
    )
    
    context = {
        'bassins_actifs': bassins_actifs
    }
    
    return render(request, 'nourriture_suggestion/rapide.html', context) 