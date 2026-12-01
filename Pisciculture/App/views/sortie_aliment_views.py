# App/views/sortie_aliment_views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from ..models.bassin_poisson import BassinPoisson
from ..forms.sortie_aliment_form import SortieAlimentForm, SortieAlimentFormSet
from ..services.sortie_aliment_service import SortieAlimentService
from ..models.mouvement_stock_aliment import MouvementStockAliment
from ..models.aliment import Aliment
from ..models.suivie_aliment import SuivieAliment

@login_required
def sortie_aliment_create(request):
    """
    Crée une demande de sortie multiple d'aliments via un formset.
    """
    if request.method == 'POST':
        form = SortieAlimentForm(request.POST)
        formset = SortieAlimentFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            try:
                code_employe = form.cleaned_data['code_employe']
                date_sortie = form.cleaned_data['date_sortie']
                bassin_poisson_id = form.cleaned_data['bassin_poisson'].id
                
                for item_form in formset:
                    aliment_id = item_form.cleaned_data['aliment'].id
                    quantite_aliment = item_form.cleaned_data['quantite_aliment']
                    
                    mouvement = SortieAlimentService.demander_sortie_aliment(
                        aliment_id=aliment_id,
                        quantite_aliment=quantite_aliment,
                        code_employe=code_employe,
                        bassin_poisson_id=bassin_poisson_id,
                        date_sortie=date_sortie,
                        description=f"Sortie de {item_form.cleaned_data['aliment'].libelle} pour nourrissage"
                    )
                
                messages.success(request, "Demande(s) de sortie d'aliment(s) enregistrée(s) en attente de validation.")
                return redirect('sortiealiment_list')
            except Exception as e:
                messages.error(request, f"Erreur lors de la demande de sortie: {str(e)}")
    else:
        form = SortieAlimentForm()
        formset = SortieAlimentFormSet()

    # Utiliser le template moderne pour les utilisateurs
    if request.user.role == 'utilisateur':
        template_name = 'utilisateur/sortie_aliment_form_modern.html'
    else:
        template_name = 'formset_sortie_aliment.html'
    
    return render(request, template_name, {
        'form': form,
        'formset': formset,
        'model_name': 'sortiealiment',
        'title': 'Demande de sortie d\'aliments pour nourrissage'
    })

@login_required
def sortie_aliment_valider(request, id):
    """
    Valide une sortie d'aliment par un admin.
    """
    if request.user.role != 'admin':
        messages.error(request, "Seul un admin peut valider les sorties.")
        return redirect('sortiealiment_list')

    mouvement = get_object_or_404(MouvementStockAliment, id=id)
    try:
        bassin_poisson = mouvement.bassin_poisson_id_temp
        bassin_label = mouvement.bassin_poisson_id_temp.id_bassin.id if bassin_poisson else '-'
    except AttributeError:
        bassin_label = '-'

    if request.method == 'POST':
        try:
            result = SortieAlimentService.valider_sortie_aliment(id)
            messages.success(request, f"Sortie validée avec succès ! Stock: {result['stock_total']} kg")
            if result['alerte_seuil']:
                messages.warning(request, f"Alerte : Stock de {result['mouvement'].aliment.libelle} ({result['stock_total']} kg) sous le seuil minimum ({result['seuil_kg']} kg).")
            return redirect('sortiealiment_list')
        except Exception as e:
            messages.error(request, f"Erreur lors de la validation: {str(e)}")
    
    # Utiliser le template moderne pour les admins
    if request.user.role == 'admin':
        template_name = 'confirm_modern.html'
    else:
        template_name = 'confirm.html'
    
    return render(request, template_name, {
        'object': mouvement,
        'model_name': 'sortiealiment',
        'message': f"Valider la sortie de {mouvement.quantite_aliment} kg de {mouvement.aliment.libelle} pour le bassin {bassin_label} ?"
    })

@login_required
def sortie_aliment_rejeter(request, id):
    """
    Rejette une sortie d'aliment par un admin.
    """
    if request.user.role != 'admin':
        messages.error(request, "Seul un admin peut rejeter les sorties.")
        return redirect('sortiealiment_list')

    mouvement = get_object_or_404(MouvementStockAliment, id=id)
    try:
        bassin_label = mouvement.bassin_poisson_id_temp.id_bassin.id if mouvement.bassin_poisson_id_temp else '-'
    except AttributeError:
        bassin_label = '-'

    if request.method == 'POST':
        raison_rejet = request.POST.get('raison_rejet', '')
        try:
            SortieAlimentService.rejeter_sortie_aliment(id, request.user.username, raison_rejet)
            messages.success(request, "Sortie rejetée avec succès.")
            return redirect('sortiealiment_list')
        except Exception as e:
            messages.error(request, f"Erreur lors du rejet: {str(e)}")
    
    # Utiliser le template moderne pour les admins
    if request.user.role == 'admin':
        template_name = 'confirm_modern.html'
    else:
        template_name = 'confirm.html'
    
    return render(request, template_name, {
        'object': mouvement,
        'model_name': 'sortiealiment',
        'message': f"Rejeter la sortie de {mouvement.quantite_aliment} kg de {mouvement.aliment.libelle} pour le bassin {bassin_label} ?",
        'show_raison_rejet': True
    })

@login_required
def sortie_aliment_list(request):
    """
    Liste tous les mouvements de stock d'aliments de type sortie.
    """
    mouvements = MouvementStockAliment.objects.filter(type_mouvement='sortie').select_related('aliment', 'employe_demandeur')
    for mouvement in mouvements:
        # Récupération des informations détaillées du bassin
        bassin_info = '-'
        if mouvement.statut == 'valide':
            suivie = SuivieAliment.objects.filter(id_mouvement_stock_aliment=mouvement).first()
            if suivie and suivie.id_bassin_poisson:
                bassin_poisson = suivie.id_bassin_poisson
                bassin_id = bassin_poisson.id_bassin.id
                quantite_actuelle = bassin_poisson.id_lot_poisson.quantite_actuelle
                nom_commun = bassin_poisson.id_lot_poisson.id_poisson.nom_commun
                bassin_info = f"Bassin {bassin_id} - {quantite_actuelle} {nom_commun}"
        elif hasattr(mouvement, 'bassin_poisson_id_temp') and mouvement.bassin_poisson_id_temp:
            bassin_poisson = mouvement.bassin_poisson_id_temp
            bassin_id = bassin_poisson.id_bassin.id
            quantite_actuelle = bassin_poisson.quantite_actuel
            nom_commun = bassin_poisson.id_lot_poisson.id_poisson.nom_commun
            bassin_info = f"Bassin {bassin_id} - {quantite_actuelle} {nom_commun}"
        
        mouvement.display_fields = {
            'aliment': mouvement.aliment.libelle,
            'quantite_aliment': mouvement.quantite_aliment,
            'bassin_poisson': bassin_info,
            'date': mouvement.date,
            'type_mouvement': mouvement.type_mouvement,
            'statut': mouvement.statut,
            'employe_demandeur': mouvement.employe_demandeur.nom if mouvement.employe_demandeur else '-'
        }
    
    stocks = []
    for aliment in Aliment.objects.all():
        stock_info = SortieAlimentService.get_stock_aliment(aliment.id)
        stocks.append(stock_info)
    
    # Utiliser le template moderne selon le rôle
    if request.user.role == 'utilisateur':
        template_name = 'utilisateur/sortie_aliment_list_modern.html'
    elif request.user.role == 'admin':
        template_name = 'admin/sortie_aliment_list_modern.html'
    else:
        template_name = 'list_sortie_aliment.html'
    
    return render(request, template_name, {
        'objects': mouvements,
        'model_name': 'sortiealiment',
        'fields': ['aliment', 'quantite_aliment', 'bassin_poisson', 'date', 'type_mouvement', 'statut', 'employe_demandeur'],
        'stocks': stocks,
        'title': 'Sorties d\'aliments pour nourrissage'
    })