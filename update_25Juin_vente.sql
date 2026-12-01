-- ============================================
-- FLUX MÉTIER COMPLET AVEC VENTES
-- ============================================

/*
=== FLUX PRINCIPAUX INTÉGRÉS ===

1. FLUX PEUPLEMENT:
   Achat alevins → Lot_Poisson → Bassin_Poisson (élevage)

2. FLUX ÉLEVAGE:
   Suivie_Bassin (mesures) → Calcul croissance → Mise à jour poids estimé
   Suivie_Aliment → Aliment_Quantite → Mouvement_Stock (consommation)

3. FLUX STOCKAGE:
   Bassin_Poisson (statut='stocke') → Stock_Poisson
   Application taux mortalité → Calcul poids total disponible

4. FLUX VENTE:
   Stock_Poisson → Vente_Detail → Vente → Transaction (recette)
   Mise à jour statut stocks (partiellement_vendu/epuise)

5. FLUX FINANCIER:
   Tous mouvements → transactions → Suivi budget global

=== LOGIQUE DE CALCULS CLÉS ===

A. CALCUL POIDS TOTAL BASSIN:
   quantite_actuelle × poids_unitaire_estime × (1 - taux_mortalite_applique/100)

B. CALCUL PRIX VENTE:
   poids_vendu_grammes × (prix_kg / 1000)

C. CALCUL TAUX MORTALITÉ DYNAMIQUE:
   taux_base + ajustement selon conditions (temp, pH, O2 hors normes)

D. CALCUL CROISSANCE:
   Basé sur suivis quotidiens et paramètres optimaux de l'espèce

E. LIBÉRATION BASSINS:
   Bassin_Poisson.statut = 'stocke' → Bassin disponible pour nouveau lot

=== AVANTAGES DE CETTE CONCEPTION ===

✓ Traçabilité complète : Du bassin au client final
✓ Gestion par vagues : Bassins libérés après stockage
✓ Calculs dynamiques : Croissance et mortalité selon conditions
✓ Flexibilité prix : Évolution des prix dans le temps
✓ Stocks fractionnés : Vente partielle possible
✓ Cohérence financière : Chaque mouvement physique → mouvement comptable
✓ Évolutivité : Structure modulaire pour ajouts futurs
*/

-- ============================================
/* 

Formule de calcul du taux de mortalité final

Taux_Mortalité_Final = Taux_Base + Facteur_Temps + Facteur_Conditions

Où :
- Taux_Base = taux de mortalité de base de l'espèce (ex: 5%)
- Facteur_Temps = (Jours_en_bassin / 30) × 2%  (2% par mois)
- Facteur_Conditions = Somme des écarts par rapport aux conditions optimales
  (ex: +1% si température trop haute, -0.5% si pH trop bas, etc.)


Facteur_Conditions = 
  + (si Temp < temp_min OU Temp > temp_max) → +3%
  + (si pH < ph_min OU pH > ph_max) → +2%  
  + (si O2 < oxy_min) → +4%
  + (si alimentation insuffisante) → +3%

*/

-- ============================================
-- SECTION 11: REQUESTES ET VUES
-- ============================================
/*

-- Stock disponible par espèce (FIFO)
SELECT 
  bp.id_poisson,
  s.id,
  s.date_stockage,
  (s.poids_total - COALESCE(SUM(v.poids_utilise), 0)) as poids_restant
FROM Stock_Poisson s
JOIN Bassin_Poisson bp ON s.id_bassin_poisson = bp.id
LEFT JOIN Vente_Detail v ON s.id = v.id_stock_poisson
GROUP BY s.id
HAVING poids_restant > 0
ORDER BY s.date_stockage ASC  -- FIFO

*/

-- ============================================
-- CALCULS DYNAMIQUES À IMPLÉMENTER
-- ============================================

/*
=== 1. CALCUL DE MORTALITÉ ===
Formule : Taux_Final = Taux_Base + Facteur_Temps + Facteur_Conditions

FUNCTION calculer_mortalite(id_bassin_poisson, date_calcul)
RETURNS decimal

Paramètres d'entrée :
- id_bassin_poisson : identifiant du bassin/lot
- date_calcul : date pour le calcul (généralement date de stockage)

Logique :
1. Récupérer taux_mortalite_base de la table Poisson
2. Calculer jours_en_bassin = date_calcul - Bassin_Poisson.date_debut
3. Facteur_Temps = (jours_en_bassin / 30) * 2%
4. Facteur_Conditions basé sur les dernières mesures de Suivie_Bassin :
   - Si temp hors [temp_min, temp_max] → +3%
   - Si pH hors [ph_min, ph_max] → +2%
   - Si O2 < oxy_min → +4%
5. Retourner MIN(taux_base + facteur_temps + facteur_conditions, 50%)

Exemple SQL :
SELECT calculer_mortalite(123, '2024-06-25') as taux_mortalite;
*/

/*
=== 2. CALCUL POIDS ESTIMÉ BASSIN ===
Calcule le poids total estimé d'un bassin à une date donnée

######################## Une fois le poids max atteint, signaler que le lot est pret a la vente ########################

FUNCTION calculer_poids_bassin(id_bassin_poisson, date_calcul)
RETURNS decimal

Logique :
1. Récupérer quantite_actuelle du Lot_Poisson
2. Récupérer dernière mesure poids_unitaire_estime de Suivie_Bassin
3. Si pas de mesure récente, utiliser poids_unitaire_initial + croissance estimée
4. Si quantite_actuelle * poids_unitaire_estime >= poids_max THEN
5. Signaler que le lot est prêt à la vente
6. Retourner quantite_actuelle * poids_unitaire_estime

Exemple SQL :
SELECT calculer_poids_bassin(456, CURRENT_DATE) as poids_total_g;
*/

/*
=== 3. CALCUL STOCK DISPONIBLE (FIFO) ===
Stock restant par espèce, trié par date (FIFO)

FUNCTION stock_disponible_fifo(id_poisson_filter)
RETURNS TABLE

Logique :
1. Joindre Stock_Poisson avec Bassin_Poisson pour avoir l'espèce
2. Calculer poids_restant = poids_total - SUM(poids_utilise des ventes)
3. Filtrer poids_restant > 0
4. Trier par date_stockage ASC (FIFO)

Exemple SQL :
SELECT * FROM stock_disponible_fifo(1) -- Stock disponible pour poisson ID=1
*/

/*
=== 4. SIMULATION VENTE FIFO ===
Simule une vente en appliquant la logique FIFO

FUNCTION simuler_vente_fifo(id_poisson, poids_demande)
RETURNS TABLE (id_stock, poids_a_prendre, ordre)

Logique :
1. Récupérer stocks disponibles FIFO pour l'espèce
2. Distribuer le poids_demande en commençant par le plus ancien
3. Si stock_restant >= poids_restant_a_servir → prendre tout le restant
4. Sinon prendre tout le stock et passer au suivant
5. Retourner la liste des stocks à utiliser avec les quantités

Exemple SQL :
SELECT * FROM simuler_vente_fifo(1, 2500) -- Vendre 2.5kg de poisson ID=1
*/

-- ============================================
-- VUES UTILITAIRES
-- ============================================

/*
=== VUE 1: ÉTAT DES BASSINS ===
Vue globale de tous les bassins et leur occupation

CREATE VIEW v_etat_bassins AS
SELECT 
    b.id as bassin_id,
    tb.libelle as type_bassin,
    b.capacite,
    bp.id as bassin_poisson_id,
    p.nom_commun as espece,
    lp.quantite_actuelle,
    bp.date_debut,
    bp.statut,
    DATEDIFF(CURRENT_DATE, bp.date_debut) as jours_elevage,
    calculer_poids_bassin(bp.id, CURRENT_DATE) as poids_estime_total
FROM Bassin b
LEFT JOIN Type_Bassin tb ON b.id_type = tb.id
LEFT JOIN Bassin_Poisson bp ON b.id = bp.id_bassin AND bp.statut = 'actif'
LEFT JOIN Lot_Poisson lp ON bp.id_lot_poisson = lp.id
LEFT JOIN Poisson p ON lp.id_poisson = p.id
ORDER BY b.id;
*/

/*
=== VUE 2: STOCK CONSOLIDÉ PAR ESPÈCE ===
Stock total disponible par espèce

CREATE VIEW v_stock_par_espece AS
SELECT 
    p.id as poisson_id,
    p.nom_commun,
    p.nom_scientifique,
    COUNT(s.id) as nb_lots_stock,
    SUM(s.poids_total - COALESCE(vente_total.poids_vendu, 0)) as poids_total_disponible,
    MIN(s.date_stockage) as stock_le_plus_ancien,
    MAX(s.date_stockage) as stock_le_plus_recent
FROM Poisson p
JOIN Bassin_Poisson bp ON p.id = (SELECT id_poisson FROM Lot_Poisson WHERE id = bp.id_lot_poisson)
JOIN Stock_Poisson s ON bp.id = s.id_bassin_poisson
LEFT JOIN (
    SELECT id_stock_poisson, SUM(poids_utilise) as poids_vendu
    FROM Vente_Detail 
    GROUP BY id_stock_poisson
) vente_total ON s.id = vente_total.id_stock_poisson
WHERE (s.poids_total - COALESCE(vente_total.poids_vendu, 0)) > 0
GROUP BY p.id, p.nom_commun, p.nom_scientifique
ORDER BY poids_total_disponible DESC;
*/

/*
=== VUE 3: SUIVI CROISSANCE PAR BASSIN ===
Évolution du poids moyen dans chaque bassin actif

CREATE VIEW v_croissance_bassins AS
SELECT 
    bp.id as bassin_poisson_id,
    b.id as bassin_id,
    p.nom_commun as espece,
    lp.poids_unitaire_initial,
    sb_recent.poids_unitaire_estime as poids_actuel,
    ((sb_recent.poids_unitaire_estime - lp.poids_unitaire_initial) / lp.poids_unitaire_initial * 100) as croissance_pct,
    bp.date_debut,
    sb_recent.date as derniere_mesure,
    DATEDIFF(sb_recent.date, bp.date_debut) as jours_elevage
FROM Bassin_Poisson bp
JOIN Bassin b ON bp.id_bassin = b.id
JOIN Lot_Poisson lp ON bp.id_lot_poisson = lp.id
JOIN Poisson p ON lp.id_poisson = p.id
LEFT JOIN (
    SELECT id_bassin_poisson, poids_unitaire_estime, date,
           ROW_NUMBER() OVER (PARTITION BY id_bassin_poisson ORDER BY date DESC) as rn
    FROM Suivie_Bassin 
    WHERE poids_unitaire_estime IS NOT NULL
) sb_recent ON bp.id = sb_recent.id_bassin_poisson AND sb_recent.rn = 1
WHERE bp.statut = 'actif'
ORDER BY croissance_pct DESC;
*/

/*
=== VUE 4: HISTORIQUE VENTES ===
Historique complet des ventes avec détails

CREATE VIEW v_historique_ventes AS
SELECT 
    v.id as vente_id,
    v.date_vente,
    v.client_nom,
    v.numero_facture,
    p.nom_commun as espece,
    vd.poids_utilise,
    vd.prix_kg,
    vd.prix_total,
    s.date_stockage as origine_stock,
    bp_origine.date_debut as origine_bassin,
    DATEDIFF(v.date_vente, s.date_stockage) as jours_en_stock
FROM Vente v
JOIN Vente_Detail vd ON v.id = vd.id_vente
JOIN Stock_Poisson s ON vd.id_stock_poisson = s.id
JOIN Bassin_Poisson bp_origine ON s.id_bassin_poisson = bp_origine.id
JOIN Lot_Poisson lp ON bp_origine.id_lot_poisson = lp.id
JOIN Poisson p ON lp.id_poisson = p.id
ORDER BY v.date_vente DESC, v.id, vd.id;
*/

/*
=== VUE 5: PERFORMANCE FINANCIÈRE ===
Tableau de bord financier par catégorie

CREATE VIEW v_performance_financiere AS
SELECT 
    cb.libelle as categorie,
    cb.type,
    COUNT(t.id) as nb_transactions,
    SUM(t.montant) as total_montant,
    AVG(t.montant) as montant_moyen,
    MIN(t.date) as premiere_transaction,
    MAX(t.date) as derniere_transaction
FROM categories_budget cb
LEFT JOIN transactions t ON cb.id = t.categorie_id
GROUP BY cb.id, cb.libelle, cb.type
ORDER BY cb.type, total_montant DESC;
*/

/*
=== VUE 6: ALERTES QUALITÉ EAU ===
Bassins avec paramètres hors normes

CREATE VIEW v_alertes_qualite AS
SELECT 
    bp.id as bassin_poisson_id,
    b.id as bassin_id,
    p.nom_commun as espece,
    sb.date as date_mesure,
    sb.temp,
    sb.ph,
    sb.oxy,
    CASE 
        WHEN sb.temp < p.temp_min OR sb.temp > p.temp_max THEN 'TEMP_HORS_NORME'
        ELSE NULL 
    END as alerte_temperature,
    CASE 
        WHEN sb.ph < p.ph_min OR sb.ph > p.ph_max THEN 'PH_HORS_NORME'
        ELSE NULL 
    END as alerte_ph,
    CASE 
        WHEN sb.oxy < p.oxy_min THEN 'OXYGENE_INSUFFISANT'
        ELSE NULL 
    END as alerte_oxygene
FROM Suivie_Bassin sb
JOIN Bassin_Poisson bp ON sb.id_bassin_poisson = bp.id
JOIN Bassin b ON bp.id_bassin = b.id
JOIN Lot_Poisson lp ON bp.id_lot_poisson = lp.id
JOIN Poisson p ON lp.id_poisson = p.id
WHERE bp.statut = 'actif'
  AND (sb.temp < p.temp_min OR sb.temp > p.temp_max 
       OR sb.ph < p.ph_min OR sb.ph > p.ph_max 
       OR sb.oxy < p.oxy_min)
ORDER BY sb.date DESC;
*/

/*
=== VUE 7: TABLEAU DE BORD PRODUCTION ===
Indicateurs clés de production

CREATE VIEW v_dashboard_production AS
SELECT 
    (SELECT COUNT(*) FROM Bassin_Poisson WHERE statut = 'actif') as bassins_actifs,
    (SELECT COUNT(*) FROM Bassin WHERE id NOT IN (SELECT id_bassin FROM Bassin_Poisson WHERE statut = 'actif')) as bassins_libres,
    (SELECT SUM(quantite_actuelle) FROM Lot_Poisson lp JOIN Bassin_Poisson bp ON lp.id = bp.id_lot_poisson WHERE bp.statut = 'actif') as poissons_en_elevage,
    (SELECT COUNT(DISTINCT p.id) FROM Poisson p JOIN Lot_Poisson lp ON p.id = lp.id_poisson JOIN Bassin_Poisson bp ON lp.id = bp.id_lot_poisson WHERE bp.statut = 'actif') as especes_en_production,
    (SELECT SUM(poids_total - COALESCE(ventes.total_vendu, 0)) FROM Stock_Poisson s LEFT JOIN (SELECT id_stock_poisson, SUM(poids_utilise) as total_vendu FROM Vente_Detail GROUP BY id_stock_poisson) ventes ON s.id = ventes.id_stock_poisson) as poids_stock_disponible,
    (SELECT SUM(montant) FROM transactions t JOIN categories_budget cb ONت.categorie_id = cb.id WHERE cb.type = 'gain' AND t.date >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)) as ca_30_jours,
    (SELECT SUM(montant) FROM transactions t JOIN categories_budget cb ON t.categorie_id = cb.id WHERE cb.type = 'depense' AND t.date >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)) as depenses_30_jours;
*/

/*
=== FLUX VENTE DIRECTE BASSIN ===

1. SÉLECTION BASSIN POUR VENTE:
   - Bassin avec statut 'actif'
   - Poissons ayant atteint taille commerciale
   - Calcul du poids disponible

2. CRÉATION VENTE DIRECTE:
   - Vente.type_vente = 'bassin'
   - Vente_Bassin avec détails (quantité, poids unitaire)
   - Mise à jour Lot_Poisson.quantite_vendue_directe
   - Mise à jour Lot_Poisson.quantite_actuelle

3. GESTION STATUTS:
   - Si quantite_actuelle = 0 → Bassin_Poisson.statut = 'vendu'
   - Si quantite_actuelle > 0 → Bassin_Poisson.statut = 'partiellement_vendu' 
   - Si tout vendu → Bassin_Poisson.date_fin = date_vente

4. CALCULS AUTOMATIQUES:
   - poids_total_vendu = quantite_vendue × poids_unitaire_vente
   - prix_total = poids_total_vendu × (prix_kg / 1000)
   - Mise à jour totaux dans Vente
*/

-- ============================================
-- VUES ADAPTÉES
-- ============================================

/*
=== VUE: BASSINS PRÊTS POUR VENTE ===
Bassins avec poissons de taille commerciale

CREATE VIEW v_bassins_prets_vente AS
SELECT 
    bp.id as bassin_poisson_id,
    b.id as bassin_id,
    p.nom_commun as espece,
    lp.quantite_actuelle,
    sb.poids_unitaire_estime,
    p.croissance_max,
    (sb.poids_unitaire_estime / p.croissance_max * 100) as pct_croissance,
    calculer_poids_bassin(bp.id, CURRENT_DATE) as poids_total_disponible,
    CASE 
        WHEN sb.poids_unitaire_estime >= p.croissance_max * 0.8 THEN 'PRET'
        WHEN sb.poids_unitaire_estime >= p.croissance_max * 0.6 THEN 'BIENTOT_PRET'
        ELSE 'EN_CROISSANCE'
    END as statut_commercial
FROM Bassin_Poisson bp
JOIN Bassin b ON bp.id_bassin = b.id
JOIN Lot_Poisson lp ON bp.id_lot_poisson = lp.id
JOIN Poisson p ON lp.id_poisson = p.id
LEFT JOIN (
    SELECT id_bassin_poisson, poids_unitaire_estime,
           ROW_NUMBER() OVER (PARTITION BY id_bassin_poisson ORDER BY date DESC) as rn
    FROM Suivie_Bassin 
    WHERE poids_unitaire_estime IS NOT NULL
) sb ON bp.id = sb.id_bassin_poisson AND sb.rn = 1
WHERE bp.statut IN ('actif', 'partiellement_vendu')
  AND lp.quantite_actuelle > 0;

/*
=== VUE: HISTORIQUE VENTES UNIFIÉE ===
Toutes les ventes (stock + bassin) dans une seule vue
*/
CREATE VIEW v_ventes_completes AS
-- Ventes depuis stock
SELECT 
    v.id as vente_id,
    v.date_vente,
    v.client_nom,
    v.type_vente,
    'STOCK' as source_type,
    s.id as source_id,
    p.nom_commun as espece,
    vd.poids_utilise as poids_vendu,
    vd.prix_kg,
    vd.prix_total,
    s.date_stockage as date_origine,
    NULL as bassin_id
FROM Vente v
JOIN Vente_Detail vd ON v.id = vd.id_vente
JOIN Stock_Poisson s ON vd.id_stock_poisson = s.id
JOIN Bassin_Poisson bp ON s.id_bassin_poisson = bp.id
JOIN Lot_Poisson lp ON bp.id_lot_poisson = lp.id
JOIN Poisson p ON lp.id_poisson = p.id
WHERE v.type_vente = 'stock'

UNION ALL

-- Ventes depuis bassin
SELECT 
    v.id as vente_id,
    v.date_vente,
    v.client_nom,
    v.type_vente,
    'BASSIN' as source_type,
    bp.id as source_id,
    p.nom_commun as espece,
    vb.poids_total_vendu as poids_vendu,
    vb.prix_kg,
    vb.prix_total,
    bp.date_debut as date_origine,
    b.id as bassin_id
FROM Vente v
JOIN Vente_Bassin vb ON v.id = vb.id_vente
JOIN Bassin_Poisson bp ON vb.id_bassin_poisson = bp.id
JOIN Bassin b ON bp.id_bassin = b.id
JOIN Lot_Poisson lp ON bp.id_lot_poisson = lp.id
JOIN Poisson p ON lp.id_poisson = p.id
WHERE v.type_vente = 'bassin'

ORDER BY date_vente DESC;

/*
=== VUE: PERFORMANCE PAR BASSIN ===
Rentabilité de chaque bassin (coûts vs ventes)
*/
CREATE VIEW v_performance_bassin AS
SELECT 
    bp.id as bassin_poisson_id,
    b.id as bassin_id,
    p.nom_commun as espece,
    lp.prix_achat_total as cout_initial,
    
    -- Coûts alimentaires
    COALESCE(SUM(msa.prix_total), 0) as cout_aliment,
    
    -- Ventes directes bassin
    COALESCE(SUM(vb.prix_total), 0) as ca_vente_bassin,
    
    -- Ventes depuis stock (si applicable)
    COALESCE(stock_ventes.ca_stock, 0) as ca_vente_stock,
    
    -- Calculs de performance
    (COALESCE(SUM(vb.prix_total), 0) + COALESCE(stock_ventes.ca_stock, 0)) as ca_total,
    (lp.prix_achat_total + COALESCE(SUM(msa.prix_total), 0)) as cout_total,
    (COALESCE(SUM(vb.prix_total), 0) + COALESCE(stock_ventes.ca_stock, 0)) - 
    (lp.prix_achat_total + COALESCE(SUM(msa.prix_total), 0)) as benefice_net,
    
    bp.date_debut,
    bp.date_fin,
    bp.statut

FROM Bassin_Poisson bp
JOIN Bassin b ON bp.id_bassin = b.id
JOIN Lot_Poisson lp ON bp.id_lot_poisson = lp.id
JOIN Poisson p ON lp.id_poisson = p.id

-- Coûts alimentaires
LEFT JOIN Suivie_Aliment sa ON bp.id = sa.id_bassin_poisson
LEFT JOIN Mouvement_Stock_Aliment msa ON sa.id_mouvement_stock_aliment = msa.id

-- Ventes directes bassin
LEFT JOIN Vente_Bassin vb ON bp.id = vb.id_bassin_poisson

-- Ventes depuis stock
LEFT JOIN (
    SELECT 
        s.id_bassin_poisson,
        SUM(vd.prix_total) as ca_stock
    FROM Stock_Poisson s
    JOIN Vente_Detail vd ON s.id = vd.id_stock_poisson
    GROUP BY s.id_bassin_poisson
) stock_ventes ON bp.id = stock_ventes.id_bassin_poisson

GROUP BY bp.id, b.id, p.nom_commun, lp.prix_achat_total, stock_ventes.ca_stock, bp.date_debut, bp.date_fin, bp.statut;

-- ============================================
-- PROCÉDURES STOCKÉES ADAPTÉES
-- ============================================

/*
=== PROCÉDURE: VENTE DIRECTE BASSIN ===
Effectue une vente directe depuis un bassin
*/
DELIMITER //
CREATE PROCEDURE vente_directe_bassin(
    IN p_bassin_poisson_id INT,
    IN p_quantite_vendue INT,
    IN p_poids_unitaire DECIMAL(10,2),
    IN p_prix_kg DECIMAL(10,2),
    IN p_client_nom VARCHAR(100),
    IN p_client_tel VARCHAR(20),
    IN p_client_adresse VARCHAR(255),
    OUT p_vente_id INT
)
BEGIN
    DECLARE v_poids_total DECIMAL(10,2);
    DECLARE v_prix_total DECIMAL(10,2);
    DECLARE v_quantite_actuelle INT;
    DECLARE v_transaction_id INT;
    
    -- Vérifier disponibilité
    SELECT quantite_actuelle INTO v_quantite_actuelle
    FROM Lot_Poisson lp
    JOIN Bassin_Poisson bp ON lp.id = bp.id_lot_poisson
    WHERE bp.id = p_bassin_poisson_id;
    
    IF v_quantite_actuelle < p_quantite_vendue THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Quantité insuffisante dans le bassin';
    END IF;
    
    -- Calculs
    SET v_poids_total = p_quantite_vendue * p_poids_unitaire;
    SET v_prix_total = v_poids_total * (p_prix_kg / 1000);
    
    START TRANSACTION;
    
    -- Créer transaction financière
    INSERT INTO transactions (categorie_id, montant, date, description)
    SELECT id, v_prix_total, CURRENT_DATE, CONCAT('Vente directe bassin - ', p_client_nom)
    FROM categories_budget WHERE libelle = 'Vente poissons' AND type = 'gain';
    
    SET v_transaction_id = LAST_INSERT_ID();
    
    -- Créer vente
    INSERT INTO Vente (client_nom, client_telephone, client_adresse, date_vente, 
                      poids_total_vendu, prix_total, type_vente, id_transaction)
    VALUES (p_client_nom, p_client_tel, p_client_adresse, CURRENT_DATE,
            v_poids_total, v_prix_total, 'bassin', v_transaction_id);
    
    SET p_vente_id = LAST_INSERT_ID();
    
    -- Créer détail vente bassin
    INSERT INTO Vente_Bassin (id_vente, id_bassin_poisson, quantite_vendue,
                             poids_unitaire_vente, poids_total_vendu, prix_kg, prix_total)
    VALUES (p_vente_id, p_bassin_poisson_id, p_quantite_vendue,
            p_poids_unitaire, v_poids_total, p_prix_kg, v_prix_total);
    
    -- Mettre à jour lot
    UPDATE Lot_Poisson lp
    JOIN Bassin_Poisson bp ON lp.id = bp.id_lot_poisson
    SET lp.quantite_actuelle = lp.quantite_actuelle - p_quantite_vendue,
        lp.quantite_vendue_directe = COALESCE(lp.quantite_vendue_directe, 0) + p_quantite_vendue
    WHERE bp.id = p_bassin_poisson_id;
    
    -- Mettre à jour statut bassin
    UPDATE Bassin_Poisson bp
    JOIN Lot_Poisson lp ON bp.id_lot_poisson = lp.id
    SET bp.statut = CASE 
        WHEN lp.quantite_actuelle = 0 THEN 'vendu'
        ELSE 'partiellement_vendu'
    END,
    bp.date_fin = CASE 
        WHEN lp.quantite_actuelle = 0 THEN CURRENT_DATE
        ELSE bp.date_fin
    END
    WHERE bp.id = p_bassin_poisson_id;
    
    COMMIT;
END //
DELIMITER ;

/*
=== PROCÉDURE: STOCK DISPONIBLE UNIFIÉ ===
Retourne le stock disponible (bassin + stock physique)
*/
DELIMITER //
CREATE PROCEDURE stock_disponible_unifie(IN p_poisson_id INT)
BEGIN
    -- Stock en bassin (prêt à vendre)
    SELECT 
        'BASSIN' as source_type,
        bp.id as source_id,
        b.id as bassin_id,
        p.nom_commun as espece,
        lp.quantite_actuelle as quantite_disponible,
        sb.poids_unitaire_estime as poids_unitaire,
        (lp.quantite_actuelle * sb.poids_unitaire_estime) as poids_total,
        bp.date_debut as date_origine,
        'DIRECT' as mode_vente
    FROM Bassin_Poisson bp
    JOIN Bassin b ON bp.id_bassin = b.id
    JOIN Lot_Poisson lp ON bp.id_lot_poisson = lp.id
    JOIN Poisson p ON lp.id_poisson = p.id
    LEFT JOIN (
        SELECT id_bassin_poisson, poids_unitaire_estime,
               ROW_NUMBER() OVER (PARTITION BY id_bassin_poisson ORDER BY date DESC) as rn
        FROM Suivie_Bassin 
        WHERE poids_unitaire_estime IS NOT NULL
    ) sb ON bp.id = sb.id_bassin_poisson AND sb.rn = 1
    WHERE p.id = p_poisson_id
      AND bp.statut IN ('actif', 'partiellement_vendu')
      AND lp.quantite_actuelle > 0
      AND sb.poids_unitaire_estime >= p.croissance_max * 0.8  -- Taille commerciale
    
    UNION ALL
    
    -- Stock physique
    SELECT 
        'STOCK' as source_type,
        s.id as source_id,
        NULL as bassin_id,
        p.nom_commun as espece,
        NULL as quantite_disponible,
        NULL as poids_unitaire,
        (s.poids_total - COALESCE(ventes.poids_vendu, 0)) as poids_total,
        s.date_stockage as date_origine,
        'FIFO' as mode_vente
    FROM Stock_Poisson s
    JOIN Bassin_Poisson bp ON s.id_bassin_poisson = bp.id
    JOIN Lot_Poisson lp ON bp.id_lot_poisson = lp.id
    JOIN Poisson p ON lp.id_poisson = p.id
    LEFT JOIN (
        SELECT id_stock_poisson, SUM(poids_utilise) as poids_vendu
        FROM Vente_Detail 
        GROUP BY id_stock_poisson
    ) ventes ON s.id = ventes.id_stock_poisson
    WHERE p.id = p_poisson_id
      AND (s.poids_total - COALESCE(ventes.poids_vendu, 0)) > 0
    
    ORDER BY date_origine ASC;
END //
DELIMITER ;

*/