# 📋 INVENTAIRE COMPLET DES PAGES - APPLICATION PISCICULTURE

## 🎨 TERMINOLOGIE CSS - STRUCTURE DE NAVIGATION

### 📍 **Partie Gauche (Sidebar)**
```css
.sidebar - Le conteneur principal de la navigation latérale
.nav-menu - La liste de navigation (ul/ol)
.nav-link - Les liens individuels de navigation (li > a)
```

### 📍 **Classes CSS Utilisées**
- `.sidebar` : Conteneur principal de la barre latérale
- `.nav-menu` : Liste des éléments de navigation
- `.nav-link` : Liens individuels dans le menu

### 📍 **Structure HTML Recommandée**
```html
<div class="sidebar">
    <nav class="nav-menu">
        <ul>
            <li><a href="/" class="nav-link">Accueil</a></li>
            <li><a href="/poisson/list/" class="nav-link">Poissons</a></li>
            <li><a href="/bassin/list/" class="nav-link">Bassins</a></li>
            <!-- ... autres liens ... -->
        </ul>
    </nav>
</div>
```

### 📍 **Styles CSS Recommandés**
```css
.sidebar {
    width: 250px;
    background-color: #f8f9fa;
    border-right: 1px solid #dee2e6;
    height: 100vh;
    position: fixed;
    left: 0;
    top: 0;
}

.nav-menu {
    padding: 1rem 0;
}

.nav-link {
    display: block;
    padding: 0.75rem 1rem;
    color: #495057;
    text-decoration: none;
    transition: all 0.3s ease;
}

.nav-link:hover {
    background-color: #e9ecef;
    color: #007bff;
}
```

### 📍 **Utilisation dans les Templates**
Ces classes CSS sont utilisées dans les templates suivants :
- `templates/base.html` : Template de base avec la sidebar
- `templates/admin/admin_dashboard.html` : Dashboard administrateur
- `templates/utilisateur/utilisateur_dashboard.html` : Dashboard utilisateur
- `templates/list.html` : Pages de liste génériques
- `templates/form.html` : Pages de formulaire génériques

### 📍 **Organisation de la Navigation**
La sidebar est organisée en sections :
1. **Gestion des Poissons** : Poissons, Lots, Associations
2. **Gestion des Bassins** : Bassins, Types de bassins
3. **Gestion des Aliments** : Aliments, Types, Achats, Sorties
4. **Suivi et Monitoring** : Suivi bassins, Stocks poissons
5. **Ressources Humaines** : Employés, Postes, Salaires
6. **Gestion Financière** : Budget, Transactions, Ventes
7. **Paramètres** : Configuration système

---

## 🏠 PAGES D'ACCUEIL ET AUTHENTIFICATION

## 🏠 PAGES D'ACCUEIL ET AUTHENTIFICATION

### 1. **Page d'accueil/Login** (`/`)
- **Template**: `templates/login.html`
- **Fonctionnalité**: Connexion utilisateur
- **URL**: `views.login_view`

### 2. **Page d'inscription** (`/inscription/`)
- **Template**: `templates/inscription.html`
- **Fonctionnalité**: Création de compte utilisateur
- **URL**: `views.inscription_view`

### 3. **Page de déconnexion** (`/logout/`)
- **Fonctionnalité**: Déconnexion utilisateur
- **URL**: `views.logout_view`

---

## 👥 DASHBOARDS UTILISATEURS

### 4. **Dashboard Administrateur** (`/administrateur/dashboard/`)
- **Template**: `templates/admin/admin_dashboard.html`
- **Fonctionnalité**: Tableau de bord administrateur avec statistiques
- **URL**: `views.admin_dashboard`

### 5. **Dashboard Utilisateur** (`/utilisateur/dashboard/`)
- **Template**: `templates/utilisateur/utilisateur_dashboard.html`
- **Fonctionnalité**: Tableau de bord utilisateur
- **URL**: `views.utilisateur_dashboard`

---

## 🐟 GESTION DES POISSONS

### 6. **Liste des poissons** (`/poisson/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage de tous les poissons
- **URL**: `views.poisson_list`

### 7. **Création de poisson** (`/poisson/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un nouveau poisson
- **URL**: `views.poisson_create`

### 8. **Modification de poisson** (`/poisson/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un poisson existant
- **URL**: `views.poisson_update`

### 9. **Suppression de poisson** (`/poisson/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.poisson_delete`

---

## 🏊 GESTION DES BASSINS

### 10. **Liste des bassins** (`/bassin/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage de tous les bassins
- **URL**: `views.bassin_list`

### 11. **Création de bassin** (`/bassin/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un nouveau bassin
- **URL**: `views.bassin_create`

### 12. **Modification de bassin** (`/bassin/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un bassin existant
- **URL**: `views.bassin_update`

### 13. **Suppression de bassin** (`/bassin/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.bassin_delete`

### 14. **Bassins disponibles** (`/bassin/disponibles/`)
- **Template**: `templates/bassins_disponibles.html`
- **Fonctionnalité**: Affichage des bassins libres
- **URL**: `views.bassins_disponibles`

---

## 🐟 GESTION DES LOTS DE POISSONS

### 15. **Liste des lots de poissons** (`/lotpoisson/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage de tous les lots
- **URL**: `views.lot_poisson_list`

### 16. **Création de lot** (`/lotpoisson/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un nouveau lot
- **URL**: `views.lot_poisson_create`

### 17. **Modification de lot** (`/lotpoisson/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un lot existant
- **URL**: `views.lot_poisson_update`

### 18. **Suppression de lot** (`/lotpoisson/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.lot_poisson_delete`

### 19. **Lots non assignés** (`/lotpoisson/non-assignes/`)
- **Template**: `templates/lots_non_assignes.html`
- **Fonctionnalité**: Affichage des lots sans bassin
- **URL**: `views.lots_non_assignes`

---

## 🏊🐟 ASSOCIATION BASSIN-POISSON

### 20. **Liste des associations** (`/bassinpoisson/list/`)
- **Template**: `templates/bassin_poisson/list.html`
- **Fonctionnalité**: Gestion des assignations/transferts
- **URL**: `bassin_poisson_views.bassin_poisson_list`

### 21. **Création d'association** (`/bassinpoisson/create/`)
- **Template**: `templates/bassin_poisson/form.html`
- **Fonctionnalité**: Assignation ou transfert de poissons
- **URL**: `bassin_poisson_views.bassin_poisson_create`

### 22. **Modification d'association** (`/bassinpoisson/update/<id>/`)
- **Template**: `templates/bassin_poisson/form.html`
- **Fonctionnalité**: Modification d'une association
- **URL**: `bassin_poisson_views.bassin_poisson_update`

### 23. **Détail d'association** (`/bassinpoisson/detail/<id>/`)
- **Template**: `templates/bassin_poisson/detail.html`
- **Fonctionnalité**: Historique complet d'un lot
- **URL**: `bassin_poisson_views.bassin_poisson_detail`

### 24. **Suppression d'association** (`/bassinpoisson/delete/<id>/`)
- **Template**: `templates/bassin_poisson/delete.html`
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `bassin_poisson_views.bassin_poisson_delete`

---

## 🥗 GESTION DES ALIMENTS

### 25. **Liste des aliments** (`/aliment/list/`)
- **Template**: `templates/list_aliment.html`
- **Fonctionnalité**: Affichage de tous les aliments
- **URL**: `views.aliment_list`

### 26. **Création d'aliment** (`/aliment/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un nouvel aliment
- **URL**: `views.aliment_create`

### 27. **Modification d'aliment** (`/aliment/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un aliment
- **URL**: `views.aliment_update`

### 28. **Suppression d'aliment** (`/aliment/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.aliment_delete`

---

## 🥗 GESTION DES TYPES D'ALIMENTS

### 29. **Liste des types d'aliments** (`/typealiment/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage des types d'aliments
- **URL**: `views.type_aliment_list`

### 30. **Création de type d'aliment** (`/typealiment/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un nouveau type
- **URL**: `views.type_aliment_create`

### 31. **Modification de type d'aliment** (`/typealiment/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un type
- **URL**: `views.type_aliment_update`

### 32. **Suppression de type d'aliment** (`/typealiment/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.type_aliment_delete`

---

## 🐟🥗 ASSOCIATION POISSON-ALIMENT

### 33. **Liste des associations poisson-aliment** (`/poissonaliment/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage des associations
- **URL**: `views.poisson_aliment_list`

### 34. **Création d'association poisson-aliment** (`/poissonaliment/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Création d'une association
- **URL**: `views.poisson_aliment_create`

### 35. **Modification d'association poisson-aliment** (`/poissonaliment/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'une association
- **URL**: `views.poisson_aliment_update`

### 36. **Suppression d'association poisson-aliment** (`/poissonaliment/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.poisson_aliment_delete`

---

## 📦 GESTION DES ACHATS D'ALIMENTS

### 37. **Liste des achats d'aliments** (`/achataliment/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage des achats
- **URL**: `views.achat_aliment_list`

### 38. **Création d'achat d'aliment** (`/achataliment/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Enregistrement d'un achat
- **URL**: `views.achat_aliment_create`

### 39. **Validation d'achat d'aliment** (`/achataliment/valider/<id>/`)
- **Fonctionnalité**: Validation d'un achat
- **URL**: `views.achat_aliment_valider`

### 40. **Rejet d'achat d'aliment** (`/achataliment/rejeter/<id>/`)
- **Fonctionnalité**: Rejet d'un achat
- **URL**: `views.achat_aliment_rejeter`

---

## 📤 GESTION DES SORTIES D'ALIMENTS

### 41. **Liste des sorties d'aliments** (`/sortiealiment/list/`)
- **Template**: `templates/list_sortie_aliment.html`
- **Fonctionnalité**: Affichage des sorties
- **URL**: `views.sortie_aliment_list`

### 42. **Création de sortie d'aliment** (`/sortiealiment/create/`)
- **Template**: `templates/formset_sortie_aliment.html`
- **Fonctionnalité**: Enregistrement d'une sortie
- **URL**: `views.sortie_aliment_create`

### 43. **Validation de sortie d'aliment** (`/sortiealiment/valider/<id>/`)
- **Fonctionnalité**: Validation d'une sortie
- **URL**: `views.sortie_aliment_valider`

### 44. **Rejet de sortie d'aliment** (`/sortiealiment/rejeter/<id>/`)
- **Fonctionnalité**: Rejet d'une sortie
- **URL**: `views.sortie_aliment_rejeter`

---

## 👥 GESTION DES RESSOURCES HUMAINES

### 45. **Liste des employés** (`/employe/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage des employés
- **URL**: `views.employe_list`

### 46. **Création d'employé** (`/employe/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un employé
- **URL**: `views.employe_create`

### 47. **Modification d'employé** (`/employe/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un employé
- **URL**: `views.employe_update`

### 48. **Suppression d'employé** (`/employe/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.employe_delete`

---

## 💼 GESTION DES POSTES

### 49. **Liste des postes** (`/poste/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage des postes
- **URL**: `views.poste_list`

### 50. **Création de poste** (`/poste/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un poste
- **URL**: `views.poste_create`

### 51. **Modification de poste** (`/poste/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un poste
- **URL**: `views.poste_update`

### 52. **Suppression de poste** (`/poste/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.poste_delete`

---

## 💰 GESTION DES SALAIRES

### 53. **Liste des historiques de salaires** (`/historiquesalaire/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage des historiques
- **URL**: `views.HistoriqueSalaire_list`

### 54. **Création d'historique de salaire** (`/historiquesalaire/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un historique
- **URL**: `views.historique_salaire_create`

### 55. **Modification d'historique de salaire** (`/historiquesalaire/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un historique
- **URL**: `views.historique_salaire_update`

### 56. **Suppression d'historique de salaire** (`/historiquesalaire/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.HistoriqueSalaire_delete`

### 57. **Modification de salaire** (`/modifier-salaire/`)
- **Fonctionnalité**: Modification du salaire d'un employé
- **URL**: `views.modifier_salaire`

---

## 💰 GESTION BUDGÉTAIRE

### 58. **Liste des catégories de budget** (`/categoriesbudget/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage des catégories
- **URL**: `views.categories_budget_list`

### 59. **Création de catégorie de budget** (`/categoriesbudget/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'une catégorie
- **URL**: `views.categories_budget_create`

### 60. **Modification de catégorie de budget** (`/categoriesbudget/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'une catégorie
- **URL**: `views.categories_budget_update`

### 61. **Suppression de catégorie de budget** (`/categoriesbudget/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.categories_budget_delete`

---

## 💰 GESTION DES TRANSACTIONS

### 62. **Liste des transactions** (`/transactions/list/`)
- **Template**: `templates/admin/transactions_list.html`
- **Fonctionnalité**: Affichage des transactions financières
- **URL**: `views.transactions_list`

---

## 💰 GESTION DES PRIX DE VENTE

### 63. **Liste des prix de vente** (`/prixvente/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage des prix
- **URL**: `views.prix_vente_list`

### 64. **Création de prix de vente** (`/prixvente/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un prix
- **URL**: `views.prix_vente_create`

### 65. **Modification de prix de vente** (`/prixvente/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un prix
- **URL**: `views.prix_vente_update`

### 66. **Suppression de prix de vente** (`/prixvente/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.prix_vente_delete`

---

## 🛒 GESTION DES VENTES

### 67. **Création de vente** (`/vente/create/`)
- **Template**: `templates/vente_form.html`
- **Fonctionnalité**: Enregistrement d'une vente
- **URL**: `views.creer_vente`

### 68. **Liste des ventes** (`/vente/liste/`)
- **Template**: `templates/listes_ventes.html`
- **Fonctionnalité**: Affichage des ventes
- **URL**: `views.liste_ventes`

---

## 📊 SUIVI ET MONITORING

### 69. **Dashboard de suivi des bassins** (`/suiviebassin/`)
- **Template**: `templates/suivie_bassin/dashboard.html`
- **Fonctionnalité**: Tableau de bord de suivi
- **URL**: `views.suivie_bassin_dashboard`

### 70. **Liste des suivis de bassins** (`/suiviebassin/list/`)
- **Template**: `templates/suivie_bassin/list.html`
- **Fonctionnalité**: Affichage des suivis
- **URL**: `views.suivie_bassin_list`

### 71. **Création de suivi de bassin** (`/suiviebassin/create/`)
- **Template**: `templates/suivie_bassin/create.html`
- **Fonctionnalité**: Ajout d'un suivi
- **URL**: `views.suivie_bassin_create`

### 72. **Modification de suivi de bassin** (`/suiviebassin/update/<id>/`)
- **Template**: `templates/suivie_bassin/update.html`
- **Fonctionnalité**: Modification d'un suivi
- **URL**: `views.suivie_bassin_update`

### 73. **Suppression de suivi de bassin** (`/suiviebassin/delete/<id>/`)
- **Template**: `templates/suivie_bassin/delete.html`
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.suivie_bassin_delete`

### 74. **Export des suivis** (`/suiviebassin/export/`)
- **Fonctionnalité**: Export CSV des données
- **URL**: `views.suivie_bassin_export_csv`

### 75. **API données de suivi** (`/suiviebassin/api/data/`)
- **Fonctionnalité**: API pour les données de suivi
- **URL**: `views.suivie_bassin_api_data`

---

## 📦 GESTION DES STOCKS DE POISSONS

### 76. **Dashboard des stocks de poissons** (`/stockpoisson/`)
- **Template**: `templates/stock_poisson/dashboard.html`
- **Fonctionnalité**: Tableau de bord des stocks
- **URL**: `views.stock_poisson_dashboard`

### 77. **Liste des stocks de poissons** (`/stockpoisson/list/`)
- **Template**: `templates/stock_poisson/list.html`
- **Fonctionnalité**: Affichage des stocks
- **URL**: `views.stock_poisson_list`

### 78. **Création de stock de poissons** (`/stockpoisson/create/`)
- **Template**: `templates/stock_poisson/create.html`
- **Fonctionnalité**: Ajout d'un stock
- **URL**: `views.stock_poisson_create`

### 79. **Modification de stock de poissons** (`/stockpoisson/update/<id>/`)
- **Template**: `templates/stock_poisson/dashboard.html`
- **Fonctionnalité**: Modification d'un stock
- **URL**: `views.stock_poisson_update`

### 80. **Suppression de stock de poissons** (`/stockpoisson/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.stock_poisson_delete`

### 81. **Export des stocks** (`/stockpoisson/export/`)
- **Fonctionnalité**: Export CSV des stocks
- **URL**: `views.stock_poisson_export_csv`

---

## ⚙️ GESTION DES PARAMÈTRES

### 82. **Liste des paramètres** (`/parametre/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage des paramètres
- **URL**: `views.parametre_list`

### 83. **Création de paramètre** (`/parametre/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un paramètre
- **URL**: `views.parametre_create`

### 84. **Modification de paramètre** (`/parametre/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un paramètre
- **URL**: `views.parametre_update`

### 85. **Suppression de paramètre** (`/parametre/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.parametre_delete`

---

## 🏊 GESTION DES TYPES DE BASSINS

### 86. **Liste des types de bassins** (`/typebassin/list/`)
- **Template**: `templates/list.html` (générique)
- **Fonctionnalité**: Affichage des types
- **URL**: `views.type_bassin_list`

### 87. **Création de type de bassin** (`/typebassin/create/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Ajout d'un type
- **URL**: `views.type_bassin_create`

### 88. **Modification de type de bassin** (`/typebassin/update/<id>/`)
- **Template**: `templates/form.html` (générique)
- **Fonctionnalité**: Modification d'un type
- **URL**: `views.type_bassin_update`

### 89. **Suppression de type de bassin** (`/typebassin/delete/<id>/`)
- **Template**: `templates/confirm.html` (générique)
- **Fonctionnalité**: Confirmation de suppression
- **URL**: `views.type_bassin_delete`

---

## 🔧 APIs ET SERVICES

### 90. **API Bassins** (`/api/bassins/`)
- **Fonctionnalité**: API pour récupérer les bassins
- **URL**: `bassin_poisson_views.api_bassins`

### 91. **API Poissons** (`/api/poissons/`)
- **Fonctionnalité**: API pour récupérer les poissons
- **URL**: `bassin_poisson_views.api_poissons`

### 92. **Suggestion de bassins** (`/bassinpoisson/suggest/`)
- **Fonctionnalité**: API pour suggérer des bassins
- **URL**: `bassin_poisson_views.bassin_suggest`

### 93. **Récupération des lots** (`/bassinpoisson/get-lots/`)
- **Fonctionnalité**: API pour récupérer les lots selon l'opération
- **URL**: `bassin_poisson_views.get_lots_by_operation`

### 94. **API Quantité bassin** (`/api/bassin-quantite/<id>/`)
- **Fonctionnalité**: API pour les quantités de bassins
- **URL**: `views.bassin_quantite_api`

---

## 📋 RÉSUMÉ PAR CATÉGORIE

### 🔐 **Authentification** (3 pages)
- Login, Inscription, Logout

### 📊 **Dashboards** (2 pages)
- Dashboard Administrateur, Dashboard Utilisateur

### 🐟 **Gestion Poissons** (4 pages)
- Liste, Création, Modification, Suppression

### 🏊 **Gestion Bassins** (5 pages)
- Liste, Création, Modification, Suppression, Disponibles

### 🐟 **Gestion Lots** (5 pages)
- Liste, Création, Modification, Suppression, Non assignés

### 🏊🐟 **Association Bassin-Poisson** (5 pages)
- Liste, Création, Modification, Détail, Suppression

### 🥗 **Gestion Aliments** (4 pages)
- Liste, Création, Modification, Suppression

### 🥗 **Types d'Aliments** (4 pages)
- Liste, Création, Modification, Suppression

### 🐟🥗 **Association Poisson-Aliment** (4 pages)
- Liste, Création, Modification, Suppression

### 📦 **Achats Aliments** (4 pages)
- Liste, Création, Validation, Rejet

### 📤 **Sorties Aliments** (4 pages)
- Liste, Création, Validation, Rejet

### 👥 **Ressources Humaines** (4 pages)
- Liste Employés, Création, Modification, Suppression

### 💼 **Postes** (4 pages)
- Liste, Création, Modification, Suppression

### 💰 **Salaires** (5 pages)
- Liste Historiques, Création, Modification, Suppression, Modifier Salaire

### 💰 **Budget** (4 pages)
- Liste Catégories, Création, Modification, Suppression

### 💰 **Transactions** (1 page)
- Liste Transactions

### 💰 **Prix de Vente** (4 pages)
- Liste, Création, Modification, Suppression

### 🛒 **Ventes** (2 pages)
- Création, Liste

### 📊 **Suivi Bassins** (6 pages)
- Dashboard, Liste, Création, Modification, Suppression, Export

### 📦 **Stocks Poissons** (6 pages)
- Dashboard, Liste, Création, Modification, Suppression, Export

### ⚙️ **Paramètres** (4 pages)
- Liste, Création, Modification, Suppression

### 🏊 **Types de Bassins** (4 pages)
- Liste, Création, Modification, Suppression

### 🔧 **APIs** (5 pages)
- API Bassins, API Poissons, Suggestions, Lots, Quantités

---

## 📊 **TOTAL : 94 PAGES**

### 📁 **Templates par dossier :**
- `templates/` : 15 fichiers génériques
- `templates/bassin_poisson/` : 4 fichiers spécialisés
- `templates/admin/` : 2 fichiers dashboard
- `templates/stock_poisson/` : 3 fichiers
- `templates/suivie_bassin/` : 5 fichiers
- `templates/utilisateur/` : 1 fichier dashboard
- `templates/bassin/` : Vide
- `templates/bassinpoisson/` : Vide

### 🎯 **Fonctionnalités principales :**
1. **Gestion des poissons et bassins**
2. **Assignation et transfert de lots**
3. **Gestion des aliments et stocks**
4. **Suivi et monitoring**
5. **Gestion des ressources humaines**
6. **Gestion financière et ventes**
7. **APIs pour interactions dynamiques**

Cette application est un système complet de gestion piscicole avec 94 pages couvrant tous les aspects de la gestion d'une pisciculture ! 