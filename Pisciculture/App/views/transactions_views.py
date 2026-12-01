# views.py
from django.shortcuts import render
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from ..models import Transactions, CategoriesBudget
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.db import connection
from django.contrib.auth.decorators import login_required

@login_required
# views.py
def transaction_detail_api(request, transaction_id):
    with connection.cursor() as cursor:
        # Essayer de récupérer les détails de vente
        cursor.execute("""
            SELECT * FROM v_transaction_vente_detail
            WHERE transaction_id = %s
        """, [transaction_id])
        
        vente_results = cursor.fetchall()
        
        if vente_results:
            # C'est une transaction de vente
            vente_columns = [col[0] for col in cursor.description]
            
            # Premier résultat pour les infos de base
            transaction_data = dict(zip(vente_columns, vente_results[0]))
            
            # Regrouper les détails de vente s'il y en a plusieurs
            vente_details = []
            for row in vente_results:
                row_dict = dict(zip(vente_columns, row))
                if row_dict['vente_detail_id']:
                    vente_details.append({
                        'id_stock_poisson': row_dict['id_stock_poisson'],
                        'poids_utilise': row_dict['poids_utilise'],
                        'prix_kg': row_dict['prix_kg'],
                        'detail_prix_total': row_dict['detail_prix_total'],
                        # Nouveaux champs pour les poissons
                        'poisson_nom_commun': row_dict['poisson_nom_commun'],
                        'poisson_nom_scientifique': row_dict['poisson_nom_scientifique'],
                        'stock_poids_total': row_dict['stock_poids_total'],
                        'stock_date_stockage': row_dict['stock_date_stockage'],
                        'lot_quantite_initiale': row_dict['lot_quantite_initiale'],
                        'lot_quantite_actuelle': row_dict['lot_quantite_actuelle']
                    })
            
            transaction_data['type'] = 'vente'
            transaction_data['vente_details'] = vente_details
            return JsonResponse(transaction_data)
        
        # Si pas de vente, essayer de récupérer les détails de salaire
        cursor.execute("""
            SELECT * FROM v_transaction_salaire_detail
            WHERE transaction_id = %s
        """, [transaction_id])
        
        salaire_results = cursor.fetchall()
        
        if salaire_results:
            # C'est une transaction de salaire
            salaire_columns = [col[0] for col in cursor.description]
            
            # Premier résultat pour les infos de base
            transaction_data = dict(zip(salaire_columns, salaire_results[0]))
            
            # Regrouper les détails de salaire s'il y en a plusieurs
            salaire_details = []
            for row in salaire_results:
                row_dict = dict(zip(salaire_columns, row))
                if row_dict['salaire_detail_id']:
                    salaire_details.append({
                        'id_employe': row_dict['id_employe'],
                        'salaire_verse': row_dict['salaire_verse'],
                        'date_paie': row_dict['date_paie'],
                        # Informations employé
                        'employe_nom': row_dict['employe_nom'],
                        'employe_code': row_dict['employe_code'],
                        'date_embauche': row_dict['date_embauche'],
                        'employe_actif': row_dict['employe_actif'],
                        # Informations poste
                        'poste_libelle': row_dict['poste_libelle'],
                        'poste_description': row_dict['poste_description'],
                        'poste_salaire_base': row_dict['poste_salaire_base']
                    })
            
            transaction_data['type'] = 'salaire'
            transaction_data['salaire_details'] = salaire_details
            return JsonResponse(transaction_data)
        
        # Si aucun détail trouvé
        return JsonResponse({'error': 'Transaction non trouvée'}, status=404)
    

@login_required 
def transactions_list(request):
    """Vue pour lister les transactions avec filtres"""
    
    # Récupération des paramètres de filtrage
    type_filter = request.GET.get('type', '')
    categorie_filter = request.GET.get('categorie', '')
    date_debut = request.GET.get('date_debut', '')
    date_fin = request.GET.get('date_fin', '')
    
    # Construction de la requête
    transactions = Transactions.objects.select_related('categorie_id').order_by('-date')
    
    # Filtrage par type (gain/depense)
    if type_filter:
        transactions = transactions.filter(categorie_id__type=type_filter)
    
    # Filtrage par catégorie
    if categorie_filter:
        transactions = transactions.filter(categorie_id=categorie_filter)
    
    # Filtrage par date
    if date_debut:
        transactions = transactions.filter(date__gte=date_debut)
    if date_fin:
        transactions = transactions.filter(date__lte=date_fin)
    
    # Récupération des catégories pour les filtres
    categories = CategoriesBudget.objects.all().order_by('libelle').values('id', 'libelle', 'type')
    
    # Calcul des totaux
    total_gains = transactions.filter(categorie_id__type='gain').aggregate(
        total=Sum('montant')
    )['total'] or 0
    
    total_depenses = transactions.filter(categorie_id__type='depense').aggregate(
        total=Sum('montant')
    )['total'] or 0
    
    # Pagination
    paginator = Paginator(transactions, 25)  # 25 transactions par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'transactions': page_obj,
        'categories': categories,
        'type_filter': type_filter,
        'categorie_filter': categorie_filter,
        'date_debut': date_debut,
        'date_fin': date_fin,
        'total_gains': total_gains,
        'total_depenses': total_depenses,
        'solde': total_gains - total_depenses,
    }
    
    return render(request, 'admin/transactions_list.html', context)