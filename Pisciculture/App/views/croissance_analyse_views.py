from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from ..models.bassin_poisson import BassinPoisson
from ..services.croissance_analyse_service import CroissanceAnalyseService
import logging

logger = logging.getLogger(__name__)

@login_required
def croissance_analyse_dashboard(request):
    """
    Dashboard principal pour l'analyse de croissance
    """
    # Récupérer tous les bassins actifs
    bassins_actifs = BassinPoisson.objects.filter(
        statut='actif',
        date_fin__isnull=True
    ).select_related(
        'id_bassin', 'id_lot_poisson', 'id_lot_poisson__id_poisson'
    )
    
    context = {
        'bassins_actifs': bassins_actifs
    }
    
    return render(request, 'croissance_analyse/dashboard.html', context)

@login_required
def croissance_analyse_bassin(request, bassin_poisson_id):
    """
    Analyse détaillée de croissance pour un bassin spécifique
    """
    try:
        analyse = CroissanceAnalyseService.get_analyse_croissance(bassin_poisson_id)
        
        # Debug: afficher les informations sur l'analyse
        logger.info(f"Analyse pour bassin {bassin_poisson_id}: {analyse}")
        
        if 'error' in analyse:
            context = {
                'error': analyse['error'],
                'bassin_poisson_id': bassin_poisson_id
            }
            return render(request, 'croissance_analyse/error.html', context)
        
        context = {
            'analyse': analyse,
            'bassin_poisson_id': bassin_poisson_id
        }
        
        return render(request, 'croissance_analyse/bassin_detail.html', context)
        
    except Exception as e:
        logger.error(f"Erreur lors de l'analyse de croissance: {str(e)}")
        context = {
            'error': f"Erreur lors de l'analyse: {str(e)}",
            'bassin_poisson_id': bassin_poisson_id
        }
        return render(request, 'croissance_analyse/error.html', context)

@login_required
def croissance_analyse_api(request, bassin_poisson_id):
    """
    API pour récupérer les données de croissance au format JSON
    """
    try:
        analyse = CroissanceAnalyseService.get_analyse_croissance(bassin_poisson_id)
        return JsonResponse(analyse)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def croissance_analyse_comparaison(request):
    """
    Page de comparaison des taux de croissance entre bassins
    """
    try:
        analyses = CroissanceAnalyseService.get_analyses_pour_tous_bassins()
        
        context = {
            'analyses': analyses
        }
        
        return render(request, 'croissance_analyse/comparaison.html', context)
        
    except Exception as e:
        logger.error(f"Erreur lors de la comparaison: {str(e)}")
        context = {
            'error': f"Erreur lors de la comparaison: {str(e)}"
        }
        return render(request, 'croissance_analyse/error.html', context) 