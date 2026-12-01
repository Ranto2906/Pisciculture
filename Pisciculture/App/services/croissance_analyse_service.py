# App/services/croissance_analyse_service.py
import logging
from decimal import Decimal
from django.db.models import Avg, Count
from django.utils import timezone
from datetime import timedelta
from ..models.suivie_bassin import SuivieBassin
from ..models.bassin_poisson import BassinPoisson
from ..models.lot_poisson import LotPoisson

logger = logging.getLogger(__name__)

class CroissanceAnalyseService:
    """
    Service pour analyser et comparer les taux de croissance des poissons
    """
    
    @staticmethod
    def get_analyse_croissance(bassin_poisson_id):
        """
        Génère une analyse complète de la croissance pour un bassin
        """
        try:
            bassin_poisson = BassinPoisson.objects.get(id=bassin_poisson_id)
            lot_poisson = bassin_poisson.id_lot_poisson
            poisson = lot_poisson.id_poisson
            
            # Récupérer tous les suivis du bassin
            suivis = SuivieBassin.objects.filter(
                id_bassin_poisson=bassin_poisson
            ).order_by('date')
            
            if not suivis:
                return {
                    'error': 'Aucun suivi disponible pour ce bassin'
                }
            
            # Calculer les données de croissance
            donnees_croissance = CroissanceAnalyseService._calculer_donnees_croissance(
                lot_poisson, poisson, suivis
            )
            
            # Calculer les statistiques
            statistiques = CroissanceAnalyseService._calculer_statistiques(
                donnees_croissance, poisson
            )
            
            return {
                'bassin_info': {
                    'id': bassin_poisson.id,
                    'bassin_id': bassin_poisson.id_bassin.id,
                    'poisson': poisson.nom_commun,
                    'quantite_actuelle': lot_poisson.quantite_actuelle,
                    'age_jours': (timezone.now().date() - lot_poisson.date_creation).days
                },
                'donnees_croissance': donnees_croissance,
                'statistiques': statistiques,
                'graphique_data': CroissanceAnalyseService._preparer_donnees_graphique(donnees_croissance)
            }
            
        except BassinPoisson.DoesNotExist:
            raise ValueError("Bassin non trouvé")
        except Exception as e:
            logger.error(f"Erreur lors de l'analyse de croissance: {str(e)}")
            raise
    
    @staticmethod
    def _calculer_donnees_croissance(lot_poisson, poisson, suivis):
        """Calcule les données de croissance estimée et réelle"""
        donnees = []
        date_creation = lot_poisson.date_creation
        poids_initial = lot_poisson.poids_unitaire_initial
        croissance_estimee = poisson.croissance_moyenne_journaliere
        
        for suivi in suivis:
            jours_ecoules = (suivi.date - date_creation).days
            
            # Croissance estimée
            poids_estime = poids_initial + (jours_ecoules * croissance_estimee)
            
            # Croissance réelle (si poids réel disponible)
            poids_reel = suivi.poids_unitaire_reel if suivi.poids_unitaire_reel else None
            
            # Taux de croissance estimé (g/jour)
            taux_estime = croissance_estimee
            
            # Taux de croissance réel (calculé entre deux mesures)
            taux_reel = None
            if poids_reel and len(donnees) > 0:
                derniere_donnee = donnees[-1]
                if derniere_donnee['poids_reel']:
                    jours_entre_mesures = (suivi.date - derniere_donnee['date']).days
                    if jours_entre_mesures > 0:
                        croissance_periode = poids_reel - derniere_donnee['poids_reel']
                        taux_reel = croissance_periode / jours_entre_mesures
            
            donnees.append({
                'date': suivi.date,
                'jours_ecoules': jours_ecoules,
                'poids_estime': float(poids_estime),
                'poids_reel': float(poids_reel) if poids_reel else None,
                'taux_estime': float(taux_estime),
                'taux_reel': float(taux_reel) if taux_reel else None,
                'temperature': float(suivi.temp) if suivi.temp else None,
                'ph': float(suivi.ph) if suivi.ph else None,
                'oxygene': float(suivi.oxygene) if suivi.oxygene else None,
                'nombre_mort': int(suivi.nombre_mort) if suivi.nombre_mort else 0
            })
        
        return donnees
    
    @staticmethod
    def _calculer_statistiques(donnees_croissance, poisson):
        """Calcule les statistiques de croissance"""
        if not donnees_croissance:
            return {}
        
        # Filtrer les données avec poids réel
        donnees_reelles = [d for d in donnees_croissance if d['poids_reel'] is not None]
        
        if not donnees_reelles:
            return {
                'message': 'Aucune donnée de poids réel disponible pour les statistiques'
            }
        
        # Calculs de base
        poids_initial = donnees_reelles[0]['poids_reel']
        poids_final = donnees_reelles[-1]['poids_reel']
        periode_jours = donnees_reelles[-1]['jours_ecoules'] - donnees_reelles[0]['jours_ecoules']
        
        # Croissance totale
        croissance_totale = poids_final - poids_initial
        
        # Taux de croissance moyen réel
        taux_reels = [d['taux_reel'] for d in donnees_reelles if d['taux_reel'] is not None]
        taux_moyen_reel = sum(taux_reels) / len(taux_reels) if taux_reels else 0
        
        # Taux de croissance estimé (théorique)
        taux_estime = float(poisson.croissance_moyenne_journaliere)
        
        # Comparaison
        difference_taux = taux_moyen_reel - taux_estime
        pourcentage_difference = (difference_taux / taux_estime * 100) if taux_estime > 0 else 0
        
        return {
            'poids_initial_g': round(poids_initial, 2),
            'poids_final_g': round(poids_final, 2),
            'croissance_totale_g': round(croissance_totale, 2),
            'periode_jours': periode_jours,
            'taux_moyen_reel_g_jour': round(taux_moyen_reel, 3),
            'taux_estime_g_jour': round(taux_estime, 3),
            'difference_taux_g_jour': round(difference_taux, 3),
            'pourcentage_difference': round(pourcentage_difference, 1),
            'nombre_mesures': len(donnees_reelles),
            'efficacite_croissance': 'excellente' if pourcentage_difference >= 10 else
                                   'bonne' if pourcentage_difference >= 0 else
                                   'moyenne' if pourcentage_difference >= -10 else 'faible'
        }
    
    @staticmethod
    def _preparer_donnees_graphique(donnees_croissance):
        """Prépare les données pour les graphiques JavaScript"""
        dates = [d['date'].strftime('%Y-%m-%d') for d in donnees_croissance]
        poids_estimes = [d['poids_estime'] for d in donnees_croissance]
        poids_reels = [d['poids_reel'] if d['poids_reel'] else None for d in donnees_croissance]
        taux_estimes = [d['taux_estime'] for d in donnees_croissance]
        taux_reels = [d['taux_reel'] if d['taux_reel'] else None for d in donnees_croissance]
        
        return {
            'labels': dates,
            'poids_estimes': poids_estimes,
            'poids_reels': poids_reels,
            'taux_estimes': taux_estimes,
            'taux_reels': taux_reels
        }
    
    @staticmethod
    def get_analyses_pour_tous_bassins():
        """Génère des analyses pour tous les bassins actifs"""
        bassins_actifs = BassinPoisson.objects.filter(
            statut='actif',
            date_fin__isnull=True
        ).select_related(
            'id_bassin', 'id_lot_poisson', 'id_lot_poisson__id_poisson'
        )
        
        analyses = []
        for bassin_poisson in bassins_actifs:
            try:
                analyse = CroissanceAnalyseService.get_analyse_croissance(bassin_poisson.id)
                if 'error' not in analyse:
                    analyses.append(analyse)
            except Exception as e:
                logger.error(f"Erreur pour le bassin {bassin_poisson.id}: {str(e)}")
                continue
        
        return analyses 