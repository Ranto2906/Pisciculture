-- Active: 1783014215025@@127.0.0.1@5432@pisciculture@public
-- Donnees de test pour l'application Pisciculture.
-- A executer sur une base PostgreSQL deja initialisee avec :
--   python manage.py migrate
-- Ce script utilise des identifiants fixes : l'utiliser sur une base de test
-- vide et ne pas le relancer tel quel.

BEGIN;

INSERT INTO "Type_Bassin" ("id", "libelle", "description") VALUES
(1, 'Grossissement', 'Bassin principal pour la croissance des poissons'),
(2, 'Alevinage', 'Bassin pour les jeunes poissons'),
(3, 'Quarantaine', 'Bassin de surveillance sanitaire');

INSERT INTO "Bassin" ("id", "capacite", "id_type", "date_creation") VALUES
(1, 120.00, 1, '2026-01-15'),
(2, 80.00, 2, '2026-02-10'),
(3, 60.00, 3, '2026-03-05');

INSERT INTO "Poisson" (
    "id", "nom_scientifique", "nom_commun", "temp_min", "temp_max",
    "ph_min", "ph_max", "oxy_min", "oxy_max",
    "croissance_moyenne_journaliere", "croissance_max",
    "quantite_aliment", "taux_mortalite_base"
) VALUES
(1, 'Oreochromis niloticus', 'Tilapia du Nil', 24.00, 30.00, 6.50, 8.50, 4.00, 8.00, 1.50, 600.00, 3.00, 2.00),
(2, 'Clarias gariepinus', 'Poisson-chat africain', 22.00, 30.00, 6.00, 8.50, 3.00, 7.00, 2.00, 900.00, 4.00, 3.00),
(3, 'Cyprinus carpio', 'Carpe commune', 18.00, 28.00, 6.50, 8.00, 4.00, 8.00, 1.20, 700.00, 3.00, 2.50);

INSERT INTO "categories_budget" ("id", "libelle", "type") VALUES
(1, 'Achat de poissons', 'depense'),
(2, 'Alimentation', 'depense'),
(3, 'Vente de poissons', 'gain'),
(4, 'Salaires', 'depense');

INSERT INTO "Transactions" ("id", "categorie_id", "montant", "date", "description") VALUES
(1, 1, 500000.00, '2026-04-01', 'Achat du lot de tilapias'),
(2, 2, 180000.00, '2026-04-03', 'Achat de nourriture pour poissons'),
(3, 3, 350000.00, '2026-10-12', 'Vente de tilapias depuis le stock'),
(4, 3, 750000.00, '2026-10-15', 'Vente de poissons directement depuis le bassin'),
(5, 4, 650000.00, '2026-10-30', 'Salaire mensuel de la responsable'),
(6, 4, 450000.00, '2026-10-30', 'Salaire mensuel du technicien'),
(7, 1, 240000.00, '2026-04-05', 'Achat du lot de poissons-chats'),
(8, 1, 210000.00, '2026-04-08', 'Achat du lot de carpes');

INSERT INTO "Poste" ("id", "libelle", "description", "Salaire_base") VALUES
(1, 'Responsable de production', 'Gestion de la pisciculture', 650000.00),
(2, 'Technicien piscicole', 'Suivi quotidien des bassins', 450000.00);

INSERT INTO "Employe" ("id", "nom", "date_embauche", "poste_id", "actif", "code") VALUES
(1, 'Rakoto', '2025-06-01', 1, TRUE, 'EMP-001'),
(2, 'Rasoa', '2025-09-15', 2, TRUE, 'EMP-002');

INSERT INTO "Type_Aliment" ("id", "libelle") VALUES
(1, 'Granules de croissance'),
(2, 'Granules de finition');

INSERT INTO "Aliment" ("id", "libelle", "seuil_kg") VALUES
(1, 'Granules croissance 3 mm', 15.00),
(2, 'Granules finition 5 mm', 10.00);

INSERT INTO "Poisson_Aliment" ("id", "id_poisson", "id_aliment", "id_type") VALUES
(1, 1, 1, 1),
(2, 1, 2, 2),
(3, 2, 2, 2),
(4, 3, 1, 1);

INSERT INTO "Lot_Poisson" (
    "id", "id_poisson", "quantite_initiale", "quantite_vendue_directe",
    "quantite_actuelle", "poids_unitaire_initial", "poids_unitaire_actuel",
    "date_creation", "prix_achat_total", "id_transaction"
) VALUES
(1, 1, 1000, 0, 950, 250.00, 500.00, '2026-04-01', 500000.00, 1),
(2, 2, 500, 0, 430, 200.00, 500.00, '2026-04-05', 240000.00, 7),
(3, 3, 700, 0, 690, 180.00, 350.00, '2026-04-08', 210000.00, 8);

INSERT INTO "Bassin_Poisson" (
    "id", "id_lot_poisson", "id_bassin", "date_debut", "date_fin", "statut"
) VALUES
(1, 1, 1, '2026-04-01', NULL, 'actif'),
(2, 2, 2, '2026-04-05', NULL, 'partiellement_vendu'),
(3, 3, 3, '2026-04-08', NULL, 'actif');

INSERT INTO "Suivie_Bassin" (
    "id", "id_bassin_poisson", "temp", "ph", "oxygene", "date",
    "poids_unitaire_reel", "poids_unitaire_estime", "nombre_mort", "id_employe"
) VALUES
(1, 1, 27.00, 7.20, 6.50, '2026-10-10', 500.00, 490.00, 2.00, 2),
(2, 2, 26.00, 7.00, 5.80, '2026-10-11', 500.00, 480.00, 3.00, 2),
(3, 3, 24.00, 7.40, 6.20, '2026-10-12', 350.00, 340.00, 1.00, 1);

INSERT INTO "Prix_Vente" ("id", "id_poisson", "prix_kg", "date_debut", "date_fin") VALUES
(1, 1, 35000.00, '2026-04-01', NULL),
(2, 2, 30000.00, '2026-04-01', NULL),
(3, 3, 28000.00, '2026-04-01', NULL);

INSERT INTO "Stock_Poisson" (
    "id", "id_bassin_poisson", "poids_total", "date_stockage", "taux_mortalite_final"
) VALUES
(1, 1, 100.00, '2026-10-01', 2.00),
(2, 3, 60.00, '2026-10-05', 1.50);

INSERT INTO "Vente" (
    "id", "client_nom", "client_telephone", "client_adresse", "date_vente",
    "poids_total_vendu", "prix_total", "type_vente", "id_transaction"
) VALUES
(1, 'Epicerie du Lac', '0340000001', 'Antananarivo', '2026-10-12', 10.00, 350000.00, 'stock', 3),
(2, 'Restaurant La Rivière', '0340000002', 'Ambohidratrimo', '2026-10-15', 25.00, 750000.00, 'bassin', 4);

INSERT INTO "Vente_Detail" (
    "id", "id_vente", "id_stock_poisson", "poids_utilise", "prix_kg", "prix_total"
) VALUES
(1, 1, 1, 10.00, 35000.00, 350000.00);

INSERT INTO "Vente_Bassin" (
    "id", "id_vente", "id_bassin_poisson", "quantite_vendue",
    "poids_unitaire_vente", "poids_total_vendu", "prix_kg", "prix_total"
) VALUES
(1, 2, 2, 50, 500.00, 25.00, 30000.00, 750000.00);

INSERT INTO "historiques_salaire" ("id", "employe_id", "date", "salaire") VALUES
(1, 1, '2026-10-30', 650000.00),
(2, 2, '2026-10-30', 450000.00);

INSERT INTO "Transaction_Salaire" (
    "id", "id_transaction", "id_employe", "salaire_verse", "date"
) VALUES
(1, 5, 1, 650000.00, '2026-10-30'),
(2, 6, 2, 450000.00, '2026-10-30');

INSERT INTO "mouvement_stock_aliment" (
    "id", "aliment_id", "quantite_aliment", "date", "type_mouvement",
    "prix_total", "transaction_id", "statut", "employe_demandeur_id",
    "date_demande", "date_validation"
) VALUES
(1, 1, 45.00, '2026-10-01', 'entree', 180000.00, 2, 'valide', 2, '2026-10-01 08:00:00+00', '2026-10-01 09:00:00+00'),
(2, 1, 5.00, '2026-10-10', 'sortie', 0.00, NULL, 'valide', 2, '2026-10-10 08:00:00+00', '2026-10-10 08:30:00+00');

INSERT INTO "Suivie_Aliment" (
    "id", "id_bassin_poisson", "date", "id_mouvement_stock_aliment", "id_employe"
) VALUES
(1, 1, '2026-10-10', 2, 2),
(2, 2, '2026-10-11', 2, 2);

INSERT INTO "Aliment_Quantite" (
    "id", "quantite_aliment", "id_aliment", "id_suivie_aliment"
) VALUES
(1, 3.00, 1, 1),
(2, 2.00, 1, 2);

-- Recalage des sequences apres l'insertion d'identifiants explicites.
SELECT setval(pg_get_serial_sequence('"Type_Bassin"', 'id'), (SELECT MAX("id") FROM "Type_Bassin"), true);
SELECT setval(pg_get_serial_sequence('"Bassin"', 'id'), (SELECT MAX("id") FROM "Bassin"), true);
SELECT setval(pg_get_serial_sequence('"Poisson"', 'id'), (SELECT MAX("id") FROM "Poisson"), true);
SELECT setval(pg_get_serial_sequence('"categories_budget"', 'id'), (SELECT MAX("id") FROM "categories_budget"), true);
SELECT setval(pg_get_serial_sequence('"Transactions"', 'id'), (SELECT MAX("id") FROM "Transactions"), true);
SELECT setval(pg_get_serial_sequence('"Poste"', 'id'), (SELECT MAX("id") FROM "Poste"), true);
SELECT setval(pg_get_serial_sequence('"Employe"', 'id'), (SELECT MAX("id") FROM "Employe"), true);
SELECT setval(pg_get_serial_sequence('"Type_Aliment"', 'id'), (SELECT MAX("id") FROM "Type_Aliment"), true);
SELECT setval(pg_get_serial_sequence('"Aliment"', 'id'), (SELECT MAX("id") FROM "Aliment"), true);
SELECT setval(pg_get_serial_sequence('"Poisson_Aliment"', 'id'), (SELECT MAX("id") FROM "Poisson_Aliment"), true);
SELECT setval(pg_get_serial_sequence('"Lot_Poisson"', 'id'), (SELECT MAX("id") FROM "Lot_Poisson"), true);
SELECT setval(pg_get_serial_sequence('"Bassin_Poisson"', 'id'), (SELECT MAX("id") FROM "Bassin_Poisson"), true);
SELECT setval(pg_get_serial_sequence('"Suivie_Bassin"', 'id'), (SELECT MAX("id") FROM "Suivie_Bassin"), true);
SELECT setval(pg_get_serial_sequence('"Prix_Vente"', 'id'), (SELECT MAX("id") FROM "Prix_Vente"), true);
SELECT setval(pg_get_serial_sequence('"Stock_Poisson"', 'id'), (SELECT MAX("id") FROM "Stock_Poisson"), true);
SELECT setval(pg_get_serial_sequence('"Vente"', 'id'), (SELECT MAX("id") FROM "Vente"), true);
SELECT setval(pg_get_serial_sequence('"Vente_Detail"', 'id'), (SELECT MAX("id") FROM "Vente_Detail"), true);
SELECT setval(pg_get_serial_sequence('"Vente_Bassin"', 'id'), (SELECT MAX("id") FROM "Vente_Bassin"), true);
SELECT setval(pg_get_serial_sequence('"historiques_salaire"', 'id'), (SELECT MAX("id") FROM "historiques_salaire"), true);
SELECT setval(pg_get_serial_sequence('"Transaction_Salaire"', 'id'), (SELECT MAX("id") FROM "Transaction_Salaire"), true);
SELECT setval(pg_get_serial_sequence('"mouvement_stock_aliment"', 'id'), (SELECT MAX("id") FROM "mouvement_stock_aliment"), true);
SELECT setval(pg_get_serial_sequence('"Suivie_Aliment"', 'id'), (SELECT MAX("id") FROM "Suivie_Aliment"), true);
SELECT setval(pg_get_serial_sequence('"Aliment_Quantite"', 'id'), (SELECT MAX("id") FROM "Aliment_Quantite"), true);

COMMIT;
