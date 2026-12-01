# App/services/nourriture_suggestion_service.py
import logging
from decimal import Decimal
from django.db.models import Q, Avg, Max, Min
from django.utils import timezone
from datetime import timedelta
from ..models.poisson import Poisson
from ..models.aliment import Aliment
from ..models.poisson_aliment import PoissonAliment
from ..models.bassin_poisson import BassinPoisson
from ..models.suivie_bassin import SuivieBassin
from ..models.suivie_aliment import SuivieAliment
from ..models.aliment_quantite import AlimentQuantite
from ..models.parametre import Parametre

logger = logging.getLogger(__name__)

class NourritureSuggestionService:
    """
    Service intelligent pour suggérer la nourriture optimale pour chaque bassin
    """
    
    @staticmethod
    def get_suggestion_nourriture(bassin_poisson_id):
        """
        Génère une suggestion complète de nourriture pour un bassin spécifique
        """
        try:
            bassin_poisson = BassinPoisson.objects.get(id=bassin_poisson_id)
            poisson = bassin_poisson.id_lot_poisson.id_poisson
            
            # Récupérer les paramètres système
            parametres = NourritureSuggestionService._get_parametres()
            
            # Analyser l'état actuel du bassin
            etat_bassin = NourritureSuggestionService._analyser_etat_bassin(bassin_poisson)
            
            # Calculer les besoins alimentaires
            besoins = NourritureSuggestionService._calculer_besoins_alimentaires(
                bassin_poisson, poisson, etat_bassin, parametres
            )
            
            # Trouver les aliments compatibles
            aliments_compatibles = NourritureSuggestionService._trouver_aliments_compatibles(poisson)
            
            # Générer les recommandations
            recommandations = NourritureSuggestionService._generer_recommandations(
                aliments_compatibles, besoins, etat_bassin
            )
            
            return {
                'bassin_info': {
                    'id': bassin_poisson.id,
                    'bassin_id': bassin_poisson.id_bassin.id,
                    'poisson': poisson.nom_commun,
                    'quantite_actuelle': bassin_poisson.id_lot_poisson.quantite_actuelle,
                    'age_jours': (timezone.now().date() - bassin_poisson.date_debut).days
                },
                'etat_bassin': etat_bassin,
                'besoins_alimentaires': besoins,
                'aliments_compatibles': aliments_compatibles,
                'recommandations': recommandations,
                'alertes': NourritureSuggestionService._generer_alertes(etat_bassin, besoins)
            }
            
        except BassinPoisson.DoesNotExist:
            raise ValueError("Bassin non trouvé")
        except Exception as e:
            logger.error(f"Erreur lors de la génération de suggestion: {str(e)}")
            raise
    
    @staticmethod
    def _get_parametres():
        """Récupère les paramètres système pour les calculs"""
        parametres = {}
        try:
            # Fréquence d'alimentation par jour
            freq_param = Parametre.objects.get(cle='alimentation_freq')
            parametres['frequence_alimentation'] = float(freq_param.valeur)
        except Parametre.DoesNotExist:
            parametres['frequence_alimentation'] = 2.0  # Par défaut 2 fois par jour
        
        try:
            # Croissance moyenne par jour
            croissance_param = Parametre.objects.get(cle='croissance_jour')
            parametres['croissance_jour'] = float(croissance_param.valeur)
        except Parametre.DoesNotExist:
            parametres['croissance_jour'] = 0.05  # 0.05g par jour par défaut
        
        return parametres
    
    @staticmethod
    def _analyser_etat_bassin(bassin_poisson):
        """Analyse l'état actuel du bassin basé sur les derniers suivis"""
        derniers_suivis = SuivieBassin.objects.filter(
            id_bassin_poisson=bassin_poisson
        ).order_by('-date')[:5]
        
        if not derniers_suivis:
            return {
                'poids_unitaire_estime': 0,
                'temperature_moyenne': 25.0,  # Valeur par défaut
                'ph_moyen': 7.0,
                'oxygene_moyen': 6.0,
                'taux_mortalite': 0,
                'sante_generale': 'bonne'
            }
        
        # Calculer les moyennes
        temp_moyenne = derniers_suivis.aggregate(Avg('temp'))['temp__avg']
        ph_moyen = derniers_suivis.aggregate(Avg('ph'))['ph__avg']
        oxygene_moyen = derniers_suivis.aggregate(Avg('oxygene'))['oxygene__avg']
        poids_estime = derniers_suivis.first().poids_unitaire_estime
        
        # Évaluer la santé générale
        sante = NourritureSuggestionService._evaluer_sante_bassin(
            temp_moyenne, ph_moyen, oxygene_moyen, derniers_suivis
        )
        
        return {
            'poids_unitaire_estime': float(poids_estime) if poids_estime else 0,
            'temperature_moyenne': float(temp_moyenne) if temp_moyenne else 25.0,
            'ph_moyen': float(ph_moyen) if ph_moyen else 7.0,
            'oxygene_moyen': float(oxygene_moyen) if oxygene_moyen else 6.0,
            'taux_mortalite': float(derniers_suivis.first().calculer_taux_mortalite()),
            'sante_generale': sante,
            'derniere_mesure': derniers_suivis.first().date
        }
    
    @staticmethod
    def _evaluer_sante_bassin(temperature, ph, oxygene, suivis):
        """Évalue la santé générale du bassin"""
        score = 0
        
        # Évaluation de la température (idéal: 25-30°C)
        if 25 <= temperature <= 30:
            score += 3
        elif 20 <= temperature <= 35:
            score += 2
        else:
            score += 1
        
        # Évaluation du pH (idéal: 6.5-8.5)
        if 6.5 <= ph <= 8.5:
            score += 3
        elif 6.0 <= ph <= 9.0:
            score += 2
        else:
            score += 1
        
        # Évaluation de l'oxygène (idéal: >5mg/L)
        if oxygene >= 5:
            score += 3
        elif oxygene >= 3:
            score += 2
        else:
            score += 1
        
        # Évaluation de la mortalité
        mortalite_recente = sum(s.nombre_mort for s in suivis[:3])
        if mortalite_recente == 0:
            score += 2
        elif mortalite_recente <= 5:
            score += 1
        else:
            score += 0
        
        # Classification
        if score >= 10:
            return 'excellente'
        elif score >= 7:
            return 'bonne'
        elif score >= 4:
            return 'moyenne'
        else:
            return 'preoccupante'
    
    @staticmethod
    def _calculer_besoins_alimentaires(bassin_poisson, poisson, etat_bassin, parametres):
        """Calcule les besoins alimentaires quotidiens"""
        quantite_poissons = bassin_poisson.id_lot_poisson.quantite_actuelle
        poids_unitaire_g = etat_bassin['poids_unitaire_estime']  # en grammes
        poids_unitaire_kg = poids_unitaire_g / 1000  # conversion en kg
        poids_total_kg = quantite_poissons * poids_unitaire_kg
        
        # Besoin alimentaire de base (par kg de poisson)
        besoin_base = float(poisson.quantite_aliment)/100
        
        # Facteurs d'ajustement
        facteur_temperature = NourritureSuggestionService._calculer_facteur_temperature(
            etat_bassin['temperature_moyenne']
        )
        facteur_age = NourritureSuggestionService._calculer_facteur_age(
            (timezone.now().date() - bassin_poisson.date_debut).days
        )
        facteur_sante = NourritureSuggestionService._calculer_facteur_sante(
            etat_bassin['sante_generale']
        )
        
        # Calcul du besoin quotidien
        besoin_quotidien = poids_total_kg * besoin_base * facteur_temperature * facteur_age * facteur_sante
        
        # Répartition par repas
        frequence = parametres['frequence_alimentation']
        besoin_par_repas = besoin_quotidien / frequence
        
        return {
            'besoin_quotidien_kg': round(besoin_quotidien, 2),
            'besoin_par_repas_kg': round(besoin_par_repas, 2),
            'frequence_alimentation': frequence,
            'poids_total_poissons_kg': round(poids_total_kg, 2),
            'facteurs': {
                'temperature': facteur_temperature,
                'age': facteur_age,
                'sante': facteur_sante
            }
        }
    
    @staticmethod
    def _calculer_facteur_temperature(temperature):
        """Ajuste l'alimentation selon la température"""
        if 25 <= temperature <= 30:
            return 1.0  # Température optimale
        elif 20 <= temperature <= 25 or 30 <= temperature <= 32:
            return 0.8  # Température acceptable
        elif 15 <= temperature <= 20 or 32 <= temperature <= 35:
            return 0.6  # Température limite
        else:
            return 0.3  # Température critique
    
    @staticmethod
    def _calculer_facteur_age(age_jours):
        """Ajuste l'alimentation selon l'âge des poissons"""
        if age_jours <= 30:
            return 1.2  # Jeunes poissons, alimentation intensive
        elif age_jours <= 90:
            return 1.0  # Croissance normale
        elif age_jours <= 180:
            return 0.9  # Croissance ralentie
        else:
            return 0.8  # Poissons matures
    
    @staticmethod
    def _calculer_facteur_sante(sante):
        """Ajuste l'alimentation selon la santé du bassin"""
        if sante == 'excellente':
            return 1.0
        elif sante == 'bonne':
            return 0.9
        elif sante == 'moyenne':
            return 0.7
        else:  # preoccupante
            return 0.5
    
    @staticmethod
    def _trouver_aliments_compatibles(poisson):
        """Trouve les aliments compatibles avec l'espèce de poisson"""
        associations = PoissonAliment.objects.filter(id_poisson=poisson).select_related(
            'id_aliment', 'id_type'
        )
        
        aliments = []
        for assoc in associations:
            try:
                # Vérifier le stock disponible
                stock_info = NourritureSuggestionService._get_stock_aliment(assoc.id_aliment.id)
                
                aliments.append({
                    'id': assoc.id_aliment.id,
                    'nom': assoc.id_aliment.libelle,
                    'type': assoc.id_type.libelle,
                    'stock_disponible': stock_info['stock_total'],
                    'seuil_alerte': stock_info['seuil_kg'],
                    'en_rupture': stock_info['stock_total'] < stock_info['seuil_kg']
                })
            except Exception as e:
                # Ignorer les aliments problématiques
                logger.warning(f"Erreur lors de l'analyse de l'aliment {assoc.id_aliment.id}: {str(e)}")
                continue
        
        return aliments
    
    @staticmethod
    def _get_stock_aliment(aliment_id):
        """Récupère les informations de stock d'un aliment"""
        try:
            aliment = Aliment.objects.get(id=aliment_id)
            # Calculer le stock disponible (entrées - sorties)
            from ..models.mouvement_stock_aliment import MouvementStockAliment
            mouvements = MouvementStockAliment.objects.filter(
                aliment_id=aliment_id,
                statut='valide'
            )
            
            stock_total = sum(
                m.quantite_aliment if m.type_mouvement == 'entree' else -m.quantite_aliment
                for m in mouvements
            )
            stock_total = max(stock_total, 0)
            
            # Gestion du seuil_kg avec valeur par défaut
            seuil_kg = aliment.seuil_kg if aliment.seuil_kg is not None else 0.0
            
            return {
                'stock_total': float(stock_total),
                'seuil_kg': float(seuil_kg)
            }
        except Aliment.DoesNotExist:
            return {'stock_total': 0, 'seuil_kg': 0}
    
    @staticmethod
    def _generer_recommandations(aliments_compatibles, besoins, etat_bassin):
        """Génère des recommandations d'alimentation spécifiques"""
        recommandations = []
        
        # Trier les aliments par priorité (stock disponible, type)
        aliments_tries = sorted(
            aliments_compatibles,
            key=lambda x: (x['en_rupture'], -x['stock_disponible'])
        )
        
        for aliment in aliments_tries:
            if aliment['en_rupture']:
                continue  # Ignorer les aliments en rupture
            
            # Calculer la quantité recommandée
            quantite_recommandee = besoins['besoin_par_repas_kg']
            
            # Ajuster selon le stock disponible
            if aliment['stock_disponible'] < quantite_recommandee:
                quantite_recommandee = aliment['stock_disponible']
            
            if quantite_recommandee > 0:
                recommandations.append({
                    'aliment_id': aliment['id'],
                    'aliment_nom': aliment['nom'],
                    'type_aliment': aliment['type'],
                    'quantite_kg': round(quantite_recommandee, 2),
                    'frequence': besoins['frequence_alimentation'],
                    'priorite': 'haute' if aliment['stock_disponible'] < aliment['seuil_alerte'] * 2 else 'normale',
                    'stock_restant': round(aliment['stock_disponible'] - quantite_recommandee, 2)
                })
        
        return recommandations
    
    @staticmethod
    def _generer_alertes(etat_bassin, besoins):
        """Génère des alertes basées sur l'état du bassin et les besoins"""
        alertes = []
        
        # Alerte température
        if etat_bassin['temperature_moyenne'] < 20 or etat_bassin['temperature_moyenne'] > 35:
            alertes.append({
                'type': 'temperature',
                'niveau': 'critique',
                'message': f"Température critique: {etat_bassin['temperature_moyenne']}°C"
            })
        elif etat_bassin['temperature_moyenne'] < 22 or etat_bassin['temperature_moyenne'] > 32:
            alertes.append({
                'type': 'temperature',
                'niveau': 'attention',
                'message': f"Température sub-optimale: {etat_bassin['temperature_moyenne']}°C"
            })
        
        # Alerte oxygène
        if etat_bassin['oxygene_moyen'] < 3:
            alertes.append({
                'type': 'oxygene',
                'niveau': 'critique',
                'message': f"Oxygène critique: {etat_bassin['oxygene_moyen']} mg/L"
            })
        elif etat_bassin['oxygene_moyen'] < 5:
            alertes.append({
                'type': 'oxygene',
                'niveau': 'attention',
                'message': f"Oxygène faible: {etat_bassin['oxygene_moyen']} mg/L"
            })
        
        # Alerte mortalité
        if etat_bassin['taux_mortalite'] > 10:
            alertes.append({
                'type': 'mortalite',
                'niveau': 'critique',
                'message': f"Taux de mortalité élevé: {etat_bassin['taux_mortalite']}%"
            })
        elif etat_bassin['taux_mortalite'] > 5:
            alertes.append({
                'type': 'mortalite',
                'niveau': 'attention',
                'message': f"Taux de mortalité anormal: {etat_bassin['taux_mortalite']}%"
            })
        
        # Alerte santé générale
        if etat_bassin['sante_generale'] == 'preoccupante':
            alertes.append({
                'type': 'sante',
                'niveau': 'critique',
                'message': "État de santé du bassin préoccupant"
            })
        
        return alertes
    
    @staticmethod
    def get_suggestions_pour_tous_bassins():
        """Génère des suggestions pour tous les bassins actifs"""
        bassins_actifs = BassinPoisson.objects.filter(
            statut='actif',
            date_fin__isnull=True
        ).select_related(
            'id_bassin', 'id_lot_poisson', 'id_lot_poisson__id_poisson'
        )
        
        suggestions = []
        for bassin_poisson in bassins_actifs:
            try:
                suggestion = NourritureSuggestionService.get_suggestion_nourriture(bassin_poisson.id)
                suggestions.append(suggestion)
            except Exception as e:
                logger.error(f"Erreur pour le bassin {bassin_poisson.id}: {str(e)}")
                continue
        
        return suggestions 