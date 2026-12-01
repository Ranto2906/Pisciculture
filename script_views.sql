CREATE OR REPLACE VIEW v_transaction_vente_detail AS
SELECT
    t.id as transaction_id,
    t.montant as transaction_montant,
    t.date as transaction_date,
    t.description as transaction_description,
   
    cb.id as categorie_id,
    cb.libelle as categorie_libelle,
    cb.type as categorie_type,
   
    v.id as vente_id,
    v.client_nom,
    v.client_telephone,
    v.client_adresse,
    v.date_vente,
    v.poids_total_vendu,
    v.prix_total as vente_prix_total,
    v.type_vente,
   
    vd.id as vente_detail_id,
    vd.id_stock_poisson,
    vd.poids_utilise,
    vd.prix_kg,
    vd.prix_total as detail_prix_total,
    
    p.id as poisson_id,
    p.nom_commun as poisson_nom_commun,
    p.nom_scientifique as poisson_nom_scientifique,
    
    sp.poids_total as stock_poids_total,
    sp.date_stockage as stock_date_stockage,
    sp.taux_mortalite_final as stock_taux_mortalite,
    
    bp.id as bassin_poisson_id,
    bp.statut as bassin_statut,
    lp.id as lot_poisson_id,
    lp.quantite_initiale as lot_quantite_initiale,
    lp.quantite_actuelle as lot_quantite_actuelle,
    lp.poids_unitaire_initial as lot_poids_unitaire_initial,
    lp.date_creation as lot_date_creation,
   
    CASE
        WHEN cb.type = 'gain' THEN 'Recette'
        WHEN cb.type = 'depense' THEN 'Dépense'
        ELSE 'Non défini'
    END as type_transaction,
   
    CASE
        WHEN v.id IS NOT NULL THEN 'Avec vente'
        ELSE 'Sans vente'
    END as statut_vente
FROM "Transactions" t
INNER JOIN "categories_budget" cb ON t.categorie_id = cb.id
INNER JOIN "Vente" v ON t.id = v.id_transaction
INNER JOIN "Vente_Detail" vd ON v.id = vd.id_vente
LEFT JOIN "Stock_Poisson" sp ON vd.id_stock_poisson = sp.id
LEFT JOIN "Bassin_Poisson" bp ON sp.id_bassin_poisson = bp.id
LEFT JOIN "Lot_Poisson" lp ON bp.id_lot_poisson = lp.id
LEFT JOIN "Poisson" p ON lp.id_poisson = p.id
ORDER BY t.date DESC, t.id DESC, vd.id;



-- Vue pour les détails des transactions de salaires
-- Vue pour les détails des transactions de salaires
CREATE OR REPLACE VIEW v_transaction_salaire_detail AS
SELECT 
    t.id as transaction_id,
    t.categorie_id,
    t.montant as transaction_montant,
    t.date as transaction_date,
    t.description as transaction_description,
    
    cb.libelle as categorie_libelle,
    cb.type as categorie_type,
    
    ts.id as salaire_detail_id,
    ts.id_employe,
    ts.salaire_verse,
    ts.date as date_paie,
    
    e.nom as employe_nom,
    e.code as employe_code,
    e.date_embauche,
    e.actif as employe_actif,
    
    p.libelle as poste_libelle,
    p.description as poste_description,
    p."Salaire_base" as poste_salaire_base,

    CASE
        WHEN cb.type = 'gain' THEN 'Recette'
        WHEN cb.type = 'depense' THEN 'Dépense'
        ELSE 'Non défini'
    END as type_transaction
    
FROM "Transactions" t
LEFT JOIN "categories_budget" cb ON t.categorie_id = cb.id
LEFT JOIN "Transaction_Salaire" ts ON t.id = ts.id_transaction
LEFT JOIN "Employe" e ON ts.id_employe = e.id
LEFT JOIN "Poste" p ON e.poste_id = p.id
WHERE cb.type LIKE 'depense' AND cb.libelle LIKE 'Salaires';