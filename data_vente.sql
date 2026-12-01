-- Active: 1751523946629@@127.0.0.1@5432@pisciculture
-- Active: 1751603531872@@127.0.0.1@3306
-- Insertion dans Type_Bassin
INSERT INTO "Type_Bassin" ("id", "libelle", "description") VALUES
(1, 'Bassin d''élevage', 'Bassin pour l''élevage intensif de poissons'),
(2, 'Bassin de stockage', 'Bassin pour stocker les poissons avant vente'),
(3, 'Bassin de quarantaine', 'Bassin pour poissons en observation');

-- Insertion dans Bassin
INSERT INTO "Bassin" ("id", "capacite", "id_type", "date_creation") VALUES
(1, 5000.00, 1, '2024-01-15'),
(2, 3000.00, 2, '2024-03-10'),
(3, 2000.00, 3, '2024-06-01');

-- Insertion dans Poisson
INSERT INTO "Poisson" ("id", "nom_scientifique", "nom_commun", "temp_min", "temp_max", "ph_min", "ph_max", "oxy_min", "oxy_max", "croissance_moyenne_journaliere", "croissance_max", "quantite_aliment", "taux_mortalite_base", "espace_occupe") VALUES
(1, 'Oreochromis niloticus', 'Tilapia du Nil', 24.0, 30.0, 6.5, 8.5, 5.0, 8.0, 0.05, 0.50, 0.02, 0.03, 0.2),
(2, 'Clarias gariepinus', 'Poisson-chat africain', 22.0, 28.0, 6.0, 9.0, 4.0, 7.0, 0.07, 0.60, 0.03, 0.04, 0.2 ),
(3, 'Cyprinus carpio', 'Carpe commune', 20.0, 26.0, 6.8, 8.0, 5.0, 7.5, 0.04, 0.45, 0.015, 0.02, 0.2);

-- Insertion dans Lot_Poisson
INSERT INTO "Lot_Poisson" ("id", "id_poisson", "quantite_initiale", "quantite_actuelle", "poids_unitaire_initial", "date_creation", "prix_achat_total", "id_transaction","quantite_vendue_directe") VALUES
(1, 1, 1000, 950, 0.2, '2024-02-01', 2000.00, 1,0),
(2, 2, 500, 480, 0.3, '2024-04-15', 1500.00, 2,0),
(3, 3, 800, 780, 0.25, '2024-07-01', 1800.00, 3,0);


-- Insertion dans Bassin_Poisson
INSERT INTO "Bassin_Poisson" ("id", "id_lot_poisson", "id_bassin", "date_debut", "date_fin", "statut") VALUES
(1, 1, 1, '2024-02-01', NULL, 'actif'),
(2, 2, 2, '2024-04-15', NULL, 'actif'),
(3, 3, 3, '2024-07-01', NULL, 'actif');

-- Insertion dans Stock_Poisson
INSERT INTO "Stock_Poisson" ("id", "id_bassin_poisson", "poids_total", "date_stockage", "taux_mortalite_final") VALUES
(1, 1, 190.00, '2024-06-01', 0.05),
(2, 2, 144.00, '2024-08-15', 0.04),
(3, 3, 195.00, '2024-09-30', 0.025);

-- Insertion dans categories_budget
INSERT INTO "categories_budget" ("id", "libelle", "type") VALUES
(1, 'Achat de poissons', 'depense'),
(2, 'Vente de poissons', 'gain'),
(3, 'Entretien des bassins', 'depense'),
(4, 'Alimentation des poissons', 'depense');

INSERT INTO "Transactions" ("categorie_id", "montant", "date", "description") VALUES
(1, 2000.00, '2024-02-01', 'Achat de lot de tilapias'),
(1, 1500.00, '2024-04-15', 'Achat de lot de poissons-chats'),
(1, 1800.00, '2024-07-01', 'Achat de lot de carpes');

INSERT INTO "Suivie_Bassin" ("id", "id_bassin_poisson", "temp", "ph", "oxygene", "date", "poids_unitaire_estime", "poids_unitaire_reel", "nombre_mort") VALUES
(1, 1, 26.5, 7.2, 6.5, '2024-06-01', 0.35, 0.40, 1),
(2, 2, 24.0, 7.8, 5.8, '2024-08-15', 0.48 , 0.50, 1),
(3, 3, 22.5, 7.0, 6.0, '2024-09-01', 0.33 , 0.35, 1);

-- Insertion dans Prix_Vente
INSERT INTO "Prix_Vente" ("id", "id_poisson", "prix_kg", "date_debut", "date_fin") VALUES
(1, 1, 12000.00, '2024-02-01', NULL),  -- Tilapia du Nil, 12 000 MGA/kg
(2, 2, 15000.00, '2024-04-15', NULL),  -- Poisson-chat africain, 15 000 MGA/kg
(3, 3, 10000.00, '2024-07-01', NULL);  -- Carpe commune, 10 000 MGA/kg


SELECT setval(pg_get_serial_sequence('Transactions', 'id'), (SELECT MAX(id) FROM Transactions)+1);