# App/views/stock_aliment_views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from ..forms.achat_aliment_form import AchatAlimentForm, AchatAlimentFormSet
from ..services.achat_aliment_service import AchatAlimentService
from ..models.mouvement_stock_aliment import MouvementStockAliment
from ..models.aliment import Aliment

@login_required
def achat_aliment_create(request):
    """
    Crée un achat multiple d'aliments via un formset.
    """
    if request.method == 'POST':
        form = AchatAlimentForm(request.POST)
        formset = AchatAlimentFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            try:
                code_employe = form.cleaned_data['code_employe']
                date_achat = form.cleaned_data['date_achat']
                
                # Créer un mouvement pour chaque aliment
                for item_form in formset:
                    aliment_id = item_form.cleaned_data['aliment'].id
                    quantite_aliment = item_form.cleaned_data['quantite_aliment']
                    prix_total = item_form.cleaned_data['prix_total']
                    
                    mouvement = AchatAlimentService.acheter_aliment(
                        aliment_id=aliment_id,
                        quantite_aliment=quantite_aliment,
                        prix_total=prix_total,
                        code_employe=code_employe,
                        date_achat=date_achat,
                        description=f"Achat de {item_form.cleaned_data['aliment'].libelle}"
                    )
                
                messages.success(request, "Achat(s) d'aliment(s) enregistré(s) en attente de validation.")
                return redirect('achataliment_list')
            except Exception as e:
                messages.error(request, f"Erreur lors de l'achat: {str(e)}")
    else:
        form = AchatAlimentForm()
        formset = AchatAlimentFormSet()

    # Utiliser le template moderne pour les utilisateurs
    if request.user.role == 'utilisateur':
        template_name = 'utilisateur/achat_aliment_form_modern.html'
    else:
        template_name = 'formset.html'
    
    return render(request, template_name, {
        'form': form,
        'formset': formset,
        'model_name': 'achataliment',
        'title': 'Achat d\'aliments'
    })

@login_required
def achat_aliment_valider(request, id):
    """
    Valide un achat d'aliment par un admin.
    """
    if request.user.role != 'admin':
        messages.error(request, "Seul un admin peut valider les achats.")
        return redirect('achataliment_list')

    mouvement = get_object_or_404(MouvementStockAliment, id=id)
    if request.method == 'POST':
        try:
            result = AchatAlimentService.valider_achat_aliment(id, request.user.username)
            messages.success(request, f"Achat validé avec succès ! Stock: {result['stock_total']} kg")
            if result['alerte_seuil']:
                messages.warning(request, f"Alerte : Stock de {result['mouvement'].aliment.libelle} ({result['stock_total']} kg) sous le seuil minimum ({result['seuil_kg']} kg).")
            return redirect('achataliment_list')
        except Exception as e:
            messages.error(request, f"Erreur lors de la validation: {str(e)}")
    
    # Utiliser le template moderne pour les admins
    if request.user.role == 'admin':
        template_name = 'confirm_modern.html'
    else:
        template_name = 'confirm.html'
    
    return render(request, template_name, {
        'object': mouvement,
        'model_name': 'achataliment',
        'message': f"Valider l'achat de {mouvement.quantite_aliment} kg de {mouvement.aliment.libelle} ?"
    })

@login_required
def achat_aliment_rejeter(request, id):
    """
    Rejette un achat d'aliment par un admin.
    """
    if request.user.role != 'admin':
        messages.error(request, "Seul un admin peut rejeter les achats.")
        return redirect('achataliment_list')

    mouvement = get_object_or_404(MouvementStockAliment, id=id)
    if request.method == 'POST':
        raison_rejet = request.POST.get('raison_rejet', '')
        try:
            AchatAlimentService.rejeter_achat_aliment(id, request.user.username, raison_rejet)
            messages.success(request, "Achat rejeté avec succès.")
            return redirect('achataliment_list')
        except Exception as e:
            messages.error(request, f"Erreur lors du rejet: {str(e)}")
    
    # Utiliser le template moderne pour les admins
    if request.user.role == 'admin':
        template_name = 'confirm_modern.html'
    else:
        template_name = 'confirm.html'
    
    return render(request, template_name, {
        'object': mouvement,
        'model_name': 'achataliment',
        'message': f"Rejeter l'achat de {mouvement.quantite_aliment} kg de {mouvement.aliment.libelle} ?",
        'show_raison_rejet': True
    })

@login_required
def achat_aliment_list(request):
    """
    Liste tous les mouvements de stock d'aliments et le stock total par aliment.
    """
    mouvements = MouvementStockAliment.objects.all().select_related('aliment', 'employe_demandeur')
    for mouvement in mouvements:
        mouvement.display_fields = {
            'aliment': mouvement.aliment.libelle,
            'quantite_aliment': mouvement.quantite_aliment,
            'prix_total': mouvement.prix_total,
            'date': mouvement.date,
            'type_mouvement': mouvement.type_mouvement,
            'statut': mouvement.statut,
            'employe_demandeur': mouvement.employe_demandeur.nom if mouvement.employe_demandeur else '-'
        }
    
    stocks = []
    for aliment in Aliment.objects.all():
        stock_info = AchatAlimentService.get_stock_aliment(aliment.id)
        stocks.append(stock_info)
    
    # Utiliser le template moderne selon le rôle
    if request.user.role == 'utilisateur':
        template_name = 'utilisateur/achat_aliment_list_modern.html'
    elif request.user.role == 'admin':
        template_name = 'admin/achat_aliment_list_modern.html'
    else:
        template_name = 'list_aliment.html'
    
    return render(request, template_name, {
        'objects': mouvements,
        'model_name': 'achataliment',
        'fields': ['aliment', 'quantite_aliment', 'prix_total', 'date', 'type_mouvement', 'statut', 'employe_demandeur'],
        'stocks': stocks,
        'title': 'Mouvements de stock d\'aliments'
    })