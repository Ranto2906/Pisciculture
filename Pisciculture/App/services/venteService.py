from datetime import date
from django.utils import timezone
from django.db import models
from ..models import BassinPoisson, LotPoisson, SuivieBassin, StockPoisson, VenteDetail
from ..models.vente_bassin import VenteBassin
from ..models.prix_vente import PrixVente
from ..models.vente import Vente
from ..models.transactions import Transactions
from ..models.categories_budget import CategoriesBudget
from ..models.suivie_aliment import SuivieAliment
from ..models.mouvement_stock_aliment import MouvementStockAliment
from django.db.models import Sum
from decimal import Decimal
from django.db.models import Sum, DecimalField


def get_prix_vente(id_bassin_poisson):
    """Récupère le prix au kg actuel pour un bassin donné."""
    try:
        bp = BassinPoisson.objects.select_related('id_lot_poisson__id_poisson').get(id=id_bassin_poisson)
        poisson = bp.id_lot_poisson.id_poisson
        today = date.today()

        prix = PrixVente.objects.filter(
            id_poisson=poisson.id,
            date_debut__lte=today
        ).filter(
            models.Q(date_fin__gte=today) | models.Q(date_fin__isnull=True)
        ).order_by('-date_debut').first()

        return prix.prix_kg if prix else None
    except BassinPoisson.DoesNotExist:
        return None


def get_poids_estime(id_bassin_poisson):
    """Récupère le poids unitaire estimé le plus récent pour un bassin donné."""
    suivi = SuivieBassin.objects.filter(id_bassin_poisson=id_bassin_poisson).order_by('-date').first()
    return suivi.poids_unitaire_estime if suivi else None


def infos_bassin_poisson(id_bassin_poisson):
    """Récupère les informations de prix et poids estimé pour un bassin."""
    prix_kg = get_prix_vente(id_bassin_poisson)
    poids_estime = get_poids_estime(id_bassin_poisson)
    return {
        'prix_kg': prix_kg,
        'poids_estime': poids_estime
    }


def incrementer_quantite_vendue(lot_poisson_id, quantite_vendue):
    """Met à jour la quantité vendue et actuelle d'un lot de poissons."""
    lot = LotPoisson.objects.get(id=lot_poisson_id)
    if lot.quantite_vendue_directe is None:
        lot.quantite_vendue_directe = 0
    lot.quantite_vendue_directe += quantite_vendue
    lot.quantite_actuelle -= quantite_vendue
    lot.save()
    return lot.quantite_actuelle


def mettre_a_jour_statut_bassin_poisson(id_bassin_poisson, statut):
    """Met à jour le statut d'un bassin_poisson."""
    bp = BassinPoisson.objects.get(id=id_bassin_poisson)
    bp.statut = statut
    bp.save()



def calculer_cout_lot_vendu(id_vente):
    """Calcule le coût proportionnel du lot vendu pour une vente donnée."""
    try:
        vente = Vente.objects.get(id=id_vente)
        if vente.type_vente == 'bassin':
            cout_lot = VenteBassin.objects.filter(id_vente=id_vente).select_related(
                'id_bassin_poisson__id_lot_poisson'
            ).aggregate(
                cout_total=Sum(
                    (models.F('quantite_vendue') * Decimal('1.0') / models.F('id_bassin_poisson__id_lot_poisson__quantite_initiale')) *
                    models.F('id_bassin_poisson__id_lot_poisson__prix_achat_total'),
                    output_field=DecimalField(max_digits=12, decimal_places=2)
                )
            )['cout_total'] or 0
        else:  # type_vente == 'stock'
            cout_lot = VenteDetail.objects.filter(id_vente=id_vente).select_related(
                'id_stock_poisson__id_bassin_poisson__id_lot_poisson'
            ).aggregate(
                cout_total=Sum(
                    (models.F('poids_utilise') * Decimal('1.0') / models.F('id_stock_poisson__poids_total')) *
                    models.F('id_stock_poisson__id_bassin_poisson__id_lot_poisson__prix_achat_total'),
                    output_field=DecimalField(max_digits=12, decimal_places=2)
                )
            )['cout_total'] or 0
        return cout_lot
    except Vente.DoesNotExist:
        raise Exception("Vente non trouvée")



def calculer_cout_aliments(id_vente):
    """Calcule le coût proportionnel des aliments utilisés pour la vente (bassin ou stock uniquement)."""
    try:
        vente = Vente.objects.get(id=id_vente)
        cout_aliments_total = 0

        if vente.type_vente == 'bassin':
            try:
                vb = VenteBassin.objects.select_related(
                    'id_bassin_poisson__id_lot_poisson'
                ).get(id_vente=id_vente)

                bp = vb.id_bassin_poisson
                lot = bp.id_lot_poisson

                quantite_initiale = lot.quantite_initiale or 0
                quantite_vendue = vb.quantite_vendue or 0
                proportion = Decimal(str(quantite_vendue)) / Decimal(str(quantite_initiale)) if quantite_initiale > 0 else 0

                date_debut = bp.date_debut
                date_fin = bp.date_fin or vente.date_vente
            except VenteBassin.DoesNotExist:
                return 0  # Aucun VenteBassin, retourner 0

        else:  # vente stock
            try:
                vd = VenteDetail.objects.select_related(
                    'id_stock_poisson__id_bassin_poisson__id_lot_poisson'
                ).get(id_vente=id_vente)

                stock = vd.id_stock_poisson
                bp = stock.id_bassin_poisson

                poids_total = stock.poids_total or 0
                poids_utilise = vd.poids_utilise or 0
                proportion = Decimal(str(poids_utilise)) / Decimal(str(poids_total)) if poids_total > 0 else 0

                date_debut = bp.date_debut
                date_fin = bp.date_fin or vente.date_vente
            except VenteDetail.DoesNotExist:
                return 0  # Aucun VenteDetail, retourner 0

        # Coût des aliments pour la période
        cout = SuivieAliment.objects.filter(
            id_bassin_poisson=bp.id,
            date__range=(date_debut, date_fin),
            id_mouvement_stock_aliment__type_mouvement='sortie'
        ).aggregate(
            total=Sum(
                'id_mouvement_stock_aliment__prix_total',
                output_field=DecimalField(max_digits=12, decimal_places=2)
            )
        )['total'] or 0

        cout_aliments_total = cout * proportion
        return cout_aliments_total
    except Vente.DoesNotExist:
        raise Exception("Vente non trouvée")
    

def calculer_benefice_perte(id_vente):
    """Calcule le bénéfice ou la perte pour une vente donnée."""
    try:
        vente = Vente.objects.get(id=id_vente)
        montant_vente = vente.prix_total
        cout_lot = calculer_cout_lot_vendu(id_vente)
        cout_aliments = calculer_cout_aliments(id_vente)
        benefice_perte = montant_vente - (cout_lot + cout_aliments)
        return {
            'montant_vente': montant_vente,
            'cout_lot': cout_lot,
            'cout_aliments': cout_aliments,
            'benefice_perte': benefice_perte
        }
    except Vente.DoesNotExist:
        raise Exception("Vente non trouvée")


def ajouter_vente_bassin(vente_obj, id_bassin_poisson, quantite_vendue, prix_total):
    """Ajoute une ligne de vente depuis un bassin et met à jour les quantités."""
    bp = BassinPoisson.objects.select_related('id_lot_poisson__id_poisson').get(id=id_bassin_poisson)
    lot = bp.id_lot_poisson

    infos = infos_bassin_poisson(id_bassin_poisson)
    prix_kg = infos.get('prix_kg')
    poids_unitaire = infos.get('poids_estime')

    if not poids_unitaire:
        raise Exception("Poids unitaire non trouvé dans le suivi")
    if not prix_kg:
        raise Exception("Aucun prix de vente disponible pour ce poisson")

    # Convertir en Decimal pour des calculs précis
    poids_unitaire = Decimal(str(poids_unitaire))
    quantite_vendue = Decimal(str(quantite_vendue))
    prix_kg = Decimal(str(prix_kg))
    prix_total = Decimal(str(prix_total))

    poids_total = poids_unitaire * quantite_vendue
    prix_poids = poids_total * prix_kg

    if prix_total < prix_poids:
        raise Exception(f"Le prix actuel {prix_total} Ar ne correspond pas au prix normal {prix_poids} Ar")

    VenteBassin.objects.create(
        id_vente=vente_obj,
        id_bassin_poisson=bp,
        quantite_vendue=int(quantite_vendue),  # Convertir en int pour IntegerField
        poids_unitaire_vente=poids_unitaire,
        poids_total_vendu=poids_total,
        prix_kg=prix_kg,
        prix_total=prix_total
    )

    qte_actuelle = incrementer_quantite_vendue(lot.id, int(quantite_vendue))
    statut = 'vendu' if qte_actuelle == 0 else 'partiellement_vendu'
    mettre_a_jour_statut_bassin_poisson(id_bassin_poisson, statut)

    return True


def ajouter_vente_detail(vente_obj, id_bassin_poisson, poids_utilise, prix_total):
    """Ajoute une ligne de vente depuis le stock et met à jour le stock."""
    stock = StockPoisson.objects.filter(
        id_bassin_poisson=id_bassin_poisson,
        poids_total__gte=poids_utilise
    ).order_by('date_stockage').first()

    if not stock:
        raise Exception("Aucun stock disponible pour ce poids")

    infos = infos_bassin_poisson(id_bassin_poisson)
    prix_kg = infos.get('prix_kg')

    if not prix_kg:
        raise Exception("Aucun prix de vente disponible pour ce poisson")

    # Convertir en Decimal pour des calculs précis
    poids_utilise = Decimal(str(poids_utilise))
    prix_kg = Decimal(str(prix_kg))
    prix_total = Decimal(str(prix_total))

    prix_poids = poids_utilise * prix_kg

    if prix_total < prix_poids:
        raise Exception(f"Le prix actuel {prix_total} Ar ne correspond pas au prix normal {prix_poids} Ar")

    VenteDetail.objects.create(
        id_vente=vente_obj,
        id_stock_poisson=stock,
        poids_utilise=poids_utilise,
        prix_kg=prix_kg,
        prix_total=prix_total
    )

    stock.poids_total -= poids_utilise
    stock.save()

    return True


def ajouter_vente(data):
    """
    Crée une transaction, une vente associée, et calcule le bénéfice/perte.
    :param data: dictionnaire contenant les champs nécessaires
    :return: tuple (objet Vente, dict avec bénéfice/perte)
    """
    # S'assure que la catégorie existe (ou la crée)
    categorie, _ = CategoriesBudget.objects.get_or_create(
        libelle__iexact="Vente de poissons",
        defaults={
            'libelle': "Vente de poissons",
            'type': 'gain'
        }
    )

    # Créer la transaction financière
    transaction = Transactions.objects.create(
        categorie_id=categorie,
        montant=data['prix_total'],
        date=timezone.now().date(),
        description=f"Vente de poisson à {data['client_nom']}"
    )

    # Créer la vente principale
    vente = Vente.objects.create(
        client_nom=data['client_nom'],
        client_telephone=data['client_telephone'],
        client_adresse=data['client_adresse'],
        date_vente=data['date_vente'],
        poids_total_vendu=data['poids_total_vendu'],
        prix_total=data['prix_total'],
        type_vente=data['type_vente'],
        id_transaction=transaction
    )

    return vente
