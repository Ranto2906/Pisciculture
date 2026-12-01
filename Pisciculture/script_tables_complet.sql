-- =====================================================
-- SCRIPT COMPLET DES TABLES - SYSTÈME DE PISCICULTURE
-- =====================================================

-- 1. TABLE DES UTILISATEURS
CREATE TABLE IF NOT EXISTS "Utilisateur" (
    "id" SERIAL PRIMARY KEY,
    "username" VARCHAR(150) UNIQUE NOT NULL,
    "email" VARCHAR(254) UNIQUE NOT NULL,
    "password" VARCHAR(128) NOT NULL,
    "nom" VARCHAR(100) NOT NULL,
    "prenom" VARCHAR(100) NOT NULL,
    "role" VARCHAR(20) NOT NULL DEFAULT 'utilisateur',
    "date_creation" DATE NOT NULL DEFAULT CURRENT_DATE,
    "is_active" BOOLEAN NOT NULL DEFAULT TRUE,
    "groups" TEXT[],
    "user_permissions" TEXT[]
);

-- 2. TABLE DES TYPES DE BASSINS
CREATE TABLE IF NOT EXISTS "TypeBassin" (
    "id" SERIAL PRIMARY KEY,
    "libelle" VARCHAR(100) NOT NULL,
    "description" TEXT
);

-- 3. TABLE DES BASSINS
CREATE TABLE IF NOT EXISTS "Bassin" (
    "id" SERIAL PRIMARY KEY,
    "capacite" DECIMAL(10,2) NOT NULL, -- Capacité en m³
    "id_type" INTEGER NOT NULL REFERENCES "TypeBassin"("id"),
    "date_creation" DATE NOT NULL DEFAULT CURRENT_DATE
);

-- 4. TABLE DES ESPÈCES DE POISSONS
CREATE TABLE IF NOT EXISTS "Poisson" (
    "id" SERIAL PRIMARY KEY,
    "nom_commun" VARCHAR(100) NOT NULL,
    "nom_scientifique" VARCHAR(100),
    "temp_min" DECIMAL(4,1) NOT NULL, -- Température minimale en °C
    "temp_max" DECIMAL(4,1) NOT NULL, -- Température maximale en °C
    "ph_min" DECIMAL(3,1) NOT NULL, -- pH minimum
    "ph_max" DECIMAL(3,1) NOT NULL, -- pH maximum
    "oxy_min" DECIMAL(4,2) NOT NULL, -- Oxygène minimum en mg/L
    "croissance_max" DECIMAL(6,2) NOT NULL, -- Poids maximum en grammes
    "id_bassin" INTEGER REFERENCES "Bassin"("id"),
    "date_peuplement" DATE
);

-- 5. TABLE DES CATÉGORIES DE BUDGET
CREATE TABLE IF NOT EXISTS "CategoriesBudget" (
    "id" SERIAL PRIMARY KEY,
    "libelle" VARCHAR(100) NOT NULL,
    "type" VARCHAR(20) NOT NULL CHECK (type IN ('recette', 'depense')),
    "description" TEXT
);

-- 6. TABLE DES TRANSACTIONS
CREATE TABLE IF NOT EXISTS "Transactions" (
    "id" SERIAL PRIMARY KEY,
    "categorie_id" INTEGER NOT NULL REFERENCES "CategoriesBudget"("id"),
    "montant" DECIMAL(10,2) NOT NULL,
    "date" DATE NOT NULL DEFAULT CURRENT_DATE,
    "description" TEXT,
    "type" VARCHAR(20) NOT NULL DEFAULT 'depense' CHECK (type IN ('recette', 'depense'))
);

-- 7. TABLE DES LOTS DE POISSONS
CREATE TABLE IF NOT EXISTS "LotPoisson" (
    "id" SERIAL PRIMARY KEY,
    "id_poisson" INTEGER NOT NULL REFERENCES "Poisson"("id"),
    "quantite_initiale" INTEGER NOT NULL,
    "quantite_vendue_directe" INTEGER NOT NULL DEFAULT 0,
    "quantite_actuelle" INTEGER NOT NULL,
    "poids_unitaire_initial" DECIMAL(6,2) NOT NULL, -- Poids en grammes
    "poids_unitaire_actuel" DECIMAL(6,2) NOT NULL, -- Poids en grammes
    "date_creation" DATE NOT NULL DEFAULT CURRENT_DATE,
    "prix_achat_total" DECIMAL(10,2) NOT NULL,
    "id_transaction" INTEGER NOT NULL REFERENCES "Transactions"("id")
);

-- 8. TABLE DES ASSOCIATIONS BASSIN-POISSON
CREATE TABLE IF NOT EXISTS "BassinPoisson" (
    "id" SERIAL PRIMARY KEY,
    "id_lot_poisson" INTEGER NOT NULL REFERENCES "LotPoisson"("id"),
    "id_bassin" INTEGER NOT NULL REFERENCES "Bassin"("id"),
    "date_debut" DATE NOT NULL DEFAULT CURRENT_DATE,
    "date_fin" DATE NULL,
    "statut" VARCHAR(20) NOT NULL DEFAULT 'actif' CHECK (statut IN ('actif', 'inactif', 'partiellement_vendu', 'vendu'))
);

-- 9. TABLE DES POSTES
CREATE TABLE IF NOT EXISTS "Poste" (
    "id" SERIAL PRIMARY KEY,
    "libelle" VARCHAR(100) NOT NULL,
    "description" TEXT,
    "salaire_base" DECIMAL(8,2) NOT NULL
);

-- 10. TABLE DES EMPLOYÉS
CREATE TABLE IF NOT EXISTS "Employe" (
    "id" SERIAL PRIMARY KEY,
    "nom" VARCHAR(100) NOT NULL,
    "prenom" VARCHAR(100) NOT NULL,
    "date_embauche" DATE NOT NULL DEFAULT CURRENT_DATE,
    "poste_id" INTEGER NOT NULL REFERENCES "Poste"("id"),
    "code" VARCHAR(20) UNIQUE NOT NULL,
    "telephone" VARCHAR(20),
    "adresse" TEXT
);

-- 11. TABLE DES HISTORIQUES DE SALAIRES
CREATE TABLE IF NOT EXISTS "HistoriquesSalaire" (
    "id" SERIAL PRIMARY KEY,
    "employe_id" INTEGER NOT NULL REFERENCES "Employe"("id"),
    "salaire" DECIMAL(8,2) NOT NULL,
    "date" DATE NOT NULL DEFAULT CURRENT_DATE,
    "motif" TEXT
);

-- 12. TABLE DES TRANSACTIONS DE SALAIRES
CREATE TABLE IF NOT EXISTS "TransactionSalaire" (
    "id" SERIAL PRIMARY KEY,
    "employe_id" INTEGER NOT NULL REFERENCES "Employe"("id"),
    "montant" DECIMAL(8,2) NOT NULL,
    "date" DATE NOT NULL DEFAULT CURRENT_DATE,
    "type" VARCHAR(20) NOT NULL DEFAULT 'paiement' CHECK (type IN ('paiement', 'avance', 'bonus')),
    "description" TEXT
);

-- 13. TABLE DES TYPES D'ALIMENTS
CREATE TABLE IF NOT EXISTS "TypeAliment" (
    "id" SERIAL PRIMARY KEY,
    "libelle" VARCHAR(100) NOT NULL,
    "description" TEXT
);

-- 14. TABLE DES ALIMENTS
CREATE TABLE IF NOT EXISTS "Aliment" (
    "id" SERIAL PRIMARY KEY,
    "libelle" VARCHAR(100) NOT NULL,
    "id_type" INTEGER NOT NULL REFERENCES "TypeAliment"("id"),
    "prix_kg" DECIMAL(8,2) NOT NULL,
    "seuil_kg" DECIMAL(8,2) NOT NULL DEFAULT 0,
    "description" TEXT
);

-- 15. TABLE DES ASSOCIATIONS POISSON-ALIMENT
CREATE TABLE IF NOT EXISTS "PoissonAliment" (
    "id" SERIAL PRIMARY KEY,
    "id_poisson" INTEGER NOT NULL REFERENCES "Poisson"("id"),
    "id_aliment" INTEGER NOT NULL REFERENCES "Aliment"("id"),
    "id_type" INTEGER NOT NULL REFERENCES "TypeAliment"("id"),
    "pourcentage" DECIMAL(5,2) NOT NULL, -- Pourcentage dans la ration
    "frequence" INTEGER NOT NULL DEFAULT 2 -- Nombre de repas par jour
);

-- 16. TABLE DES QUANTITÉS D'ALIMENTS
CREATE TABLE IF NOT EXISTS "AlimentQuantite" (
    "id" SERIAL PRIMARY KEY,
    "id_aliment" INTEGER NOT NULL REFERENCES "Aliment"("id"),
    "quantite" DECIMAL(8,2) NOT NULL,
    "date" DATE NOT NULL DEFAULT CURRENT_DATE,
    "type" VARCHAR(20) NOT NULL CHECK (type IN ('entree', 'sortie')),
    "description" TEXT
);

-- 17. TABLE DES MOUVEMENTS DE STOCK D'ALIMENTS
CREATE TABLE IF NOT EXISTS "MouvementStockAliment" (
    "id" SERIAL PRIMARY KEY,
    "id_aliment" INTEGER NOT NULL REFERENCES "Aliment"("id"),
    "quantite" DECIMAL(8,2) NOT NULL,
    "type_mouvement" VARCHAR(20) NOT NULL CHECK (type_mouvement IN ('entree', 'sortie')),
    "date" DATE NOT NULL DEFAULT CURRENT_DATE,
    "prix_unitaire" DECIMAL(8,2),
    "description" TEXT
);

-- 18. TABLE DES MOUVEMENTS DE STOCK DE MATÉRIEL
CREATE TABLE IF NOT EXISTS "MouvementStockMateriel" (
    "id" SERIAL PRIMARY KEY,
    "id_materiel" INTEGER NOT NULL,
    "quantite" INTEGER NOT NULL,
    "type_mouvement" VARCHAR(20) NOT NULL CHECK (type_mouvement IN ('entree', 'sortie')),
    "date" DATE NOT NULL DEFAULT CURRENT_DATE,
    "prix_unitaire" DECIMAL(8,2),
    "description" TEXT
);

-- 19. TABLE DES MATÉRIELS
CREATE TABLE IF NOT EXISTS "Materiel" (
    "id" SERIAL PRIMARY KEY,
    "nom" VARCHAR(100) NOT NULL,
    "description" TEXT,
    "quantite_stock" INTEGER NOT NULL DEFAULT 0,
    "seuil_alerte" INTEGER NOT NULL DEFAULT 0,
    "prix_unitaire" DECIMAL(8,2)
);

-- 20. TABLE DES PRIX DE VENTE
CREATE TABLE IF NOT EXISTS "PrixVente" (
    "id" SERIAL PRIMARY KEY,
    "id_poisson" INTEGER NOT NULL REFERENCES "Poisson"("id"),
    "prix_kg" DECIMAL(8,2) NOT NULL,
    "date_debut" DATE NOT NULL DEFAULT CURRENT_DATE,
    "date_fin" DATE NULL,
    "description" TEXT
);

-- 21. TABLE DES VENTES
CREATE TABLE IF NOT EXISTS "Vente" (
    "id" SERIAL PRIMARY KEY,
    "date_vente" DATE NOT NULL DEFAULT CURRENT_DATE,
    "client_nom" VARCHAR(100),
    "client_telephone" VARCHAR(20),
    "montant_total" DECIMAL(10,2) NOT NULL,
    "mode_paiement" VARCHAR(20) NOT NULL DEFAULT 'especes' CHECK (mode_paiement IN ('especes', 'cheque', 'virement')),
    "statut" VARCHAR(20) NOT NULL DEFAULT 'validee' CHECK (statut IN ('en_attente', 'validee', 'annulee')),
    "description" TEXT
);

-- 22. TABLE DES DÉTAILS DE VENTE
CREATE TABLE IF NOT EXISTS "VenteDetail" (
    "id" SERIAL PRIMARY KEY,
    "id_vente" INTEGER NOT NULL REFERENCES "Vente"("id"),
    "id_stock_poisson" INTEGER,
    "id_bassin_poisson" INTEGER,
    "quantite" INTEGER NOT NULL,
    "poids_utilise" DECIMAL(8,2) NOT NULL,
    "prix_unitaire" DECIMAL(8,2) NOT NULL,
    "prix_total" DECIMAL(10,2) NOT NULL
);

-- 23. TABLE DES VENTES DE BASSINS
CREATE TABLE IF NOT EXISTS "VenteBassin" (
    "id" SERIAL PRIMARY KEY,
    "id_vente" INTEGER NOT NULL REFERENCES "Vente"("id"),
    "id_bassin_poisson" INTEGER NOT NULL REFERENCES "BassinPoisson"("id"),
    "quantite_vendue" INTEGER NOT NULL,
    "prix_unitaire" DECIMAL(8,2) NOT NULL,
    "prix_total" DECIMAL(10,2) NOT NULL
);

-- 24. TABLE DES STOCKS DE POISSONS
CREATE TABLE IF NOT EXISTS "StockPoisson" (
    "id" SERIAL PRIMARY KEY,
    "id_bassin_poisson" INTEGER NOT NULL REFERENCES "BassinPoisson"("id"),
    "poids_total" DECIMAL(8,2) NOT NULL,
    "date_stockage" DATE NOT NULL DEFAULT CURRENT_DATE,
    "statut" VARCHAR(20) NOT NULL DEFAULT 'disponible' CHECK (statut IN ('disponible', 'vendu', 'perime')),
    "description" TEXT
);

-- 25. TABLE DES SUIVIS D'ALIMENTS
CREATE TABLE IF NOT EXISTS "SuivieAliment" (
    "id" SERIAL PRIMARY KEY,
    "id_bassin_poisson" INTEGER NOT NULL REFERENCES "BassinPoisson"("id"),
    "id_aliment" INTEGER NOT NULL REFERENCES "Aliment"("id"),
    "quantite_utilisee" DECIMAL(8,2) NOT NULL,
    "date" DATE NOT NULL DEFAULT CURRENT_DATE,
    "heure" TIME,
    "observations" TEXT
);

-- 26. TABLE DES SUIVIS DE BASSINS
CREATE TABLE IF NOT EXISTS "SuivieBassin" (
    "id" SERIAL PRIMARY KEY,
    "id_bassin_poisson" INTEGER NOT NULL REFERENCES "BassinPoisson"("id"),
    "date" DATE NOT NULL DEFAULT CURRENT_DATE,
    "heure" TIME,
    "temperature" DECIMAL(4,1),
    "ph" DECIMAL(3,1),
    "oxygene" DECIMAL(4,2),
    "poids_unitaire_estime" DECIMAL(6,2),
    "mortalite" INTEGER DEFAULT 0,
    "observations" TEXT
);

-- 27. TABLE DES PARAMÈTRES (NOUVELLE TABLE)
CREATE TABLE IF NOT EXISTS "Parametre" (
    "id" SERIAL PRIMARY KEY,
    "cle" VARCHAR(100) UNIQUE NOT NULL,
    "valeur" DECIMAL(10,2) NOT NULL,
    "description" VARCHAR(255)
);

-- =====================================================
-- INSERTION DES DONNÉES DE BASE
-- =====================================================

-- Insertion des types de bassins de base
INSERT INTO "TypeBassin" ("libelle", "description") VALUES
('Bassin en terre', 'Bassin traditionnel creusé dans le sol'),
('Bassin en béton', 'Bassin en béton armé'),
('Bassin en fibre de verre', 'Bassin moderne en matériaux composites'),
('Cage flottante', 'Cage installée dans un plan d''eau naturel')
ON CONFLICT DO NOTHING;

-- Insertion des catégories de budget de base
INSERT INTO "CategoriesBudget" ("libelle", "type", "description") VALUES
('Achat poissons', 'depense', 'Achat de poissons pour l''élevage'),
('Achat aliments', 'depense', 'Achat d''aliments pour poissons'),
('Vente poissons', 'recette', 'Vente de poissons'),
('Salaires', 'depense', 'Paiement des employés'),
('Maintenance', 'depense', 'Maintenance des équipements'),
('Électricité', 'depense', 'Consommation électrique'),
('Eau', 'depense', 'Consommation d''eau')
ON CONFLICT DO NOTHING;

-- Insertion des postes de base
INSERT INTO "Poste" ("libelle", "description", "salaire_base") VALUES
('Ouvrier piscicole', 'Travaux d''élevage et maintenance', 150000.00),
('Technicien', 'Gestion technique des bassins', 200000.00),
('Responsable', 'Gestion générale de l''exploitation', 300000.00),
('Vendeur', 'Commercialisation des produits', 180000.00)
ON CONFLICT DO NOTHING;

-- Insertion des types d'aliments de base
INSERT INTO "TypeAliment" ("libelle", "description") VALUES
('Granulés', 'Aliments granulés commerciaux'),
('Farine', 'Farine de poisson ou végétale'),
('Végétaux', 'Aliments végétaux frais'),
('Complément', 'Compléments vitaminés et minéraux')
ON CONFLICT DO NOTHING;

-- Insertion des paramètres par défaut
INSERT INTO "Parametre" ("cle", "valeur", "description") VALUES
('fish_density', 120.00, 'Nombre de poissons par m³ (densité d''élevage)'),
('temp_opt_min', 25.00, 'Température optimale minimale en °C'),
('temp_opt_max', 30.00, 'Température optimale maximale en °C'),
('ph_min', 6.50, 'pH minimum acceptable'),
('ph_max', 8.50, 'pH maximum acceptable'),
('oxy_min', 5.00, 'Oxygène minimum en mg/L'),
('alimentation_freq', 2.00, 'Fréquence d''alimentation par jour'),
('croissance_jour', 0.05, 'Croissance moyenne par jour en grammes')
ON CONFLICT DO NOTHING;

-- =====================================================
-- INDEX POUR OPTIMISER LES PERFORMANCES
-- =====================================================

-- Index sur les clés étrangères
CREATE INDEX IF NOT EXISTS idx_bassin_type ON "Bassin"("id_type");
CREATE INDEX IF NOT EXISTS idx_poisson_bassin ON "Poisson"("id_bassin");
CREATE INDEX IF NOT EXISTS idx_lot_poisson_poisson ON "LotPoisson"("id_poisson");
CREATE INDEX IF NOT EXISTS idx_lot_poisson_transaction ON "LotPoisson"("id_transaction");
CREATE INDEX IF NOT EXISTS idx_bassin_poisson_lot ON "BassinPoisson"("id_lot_poisson");
CREATE INDEX IF NOT EXISTS idx_bassin_poisson_bassin ON "BassinPoisson"("id_bassin");
CREATE INDEX IF NOT EXISTS idx_employe_poste ON "Employe"("poste_id");
CREATE INDEX IF NOT EXISTS idx_aliment_type ON "Aliment"("id_type");
CREATE INDEX IF NOT EXISTS idx_poisson_aliment_poisson ON "PoissonAliment"("id_poisson");
CREATE INDEX IF NOT EXISTS idx_poisson_aliment_aliment ON "PoissonAliment"("id_aliment");
CREATE INDEX IF NOT EXISTS idx_vente_detail_vente ON "VenteDetail"("id_vente");
CREATE INDEX IF NOT EXISTS idx_suivie_bassin_bassin_poisson ON "SuivieBassin"("id_bassin_poisson");
CREATE INDEX IF NOT EXISTS idx_suivie_aliment_bassin_poisson ON "SuivieAliment"("id_bassin_poisson");

-- Index sur les dates pour les requêtes temporelles
CREATE INDEX IF NOT EXISTS idx_lot_poisson_date_creation ON "LotPoisson"("date_creation");
CREATE INDEX IF NOT EXISTS idx_bassin_poisson_date_debut ON "BassinPoisson"("date_debut");
CREATE INDEX IF NOT EXISTS idx_vente_date_vente ON "Vente"("date_vente");
CREATE INDEX IF NOT EXISTS idx_suivie_bassin_date ON "SuivieBassin"("date");

-- Index sur les statuts pour les filtres
CREATE INDEX IF NOT EXISTS idx_bassin_poisson_statut ON "BassinPoisson"("statut");
CREATE INDEX IF NOT EXISTS idx_vente_statut ON "Vente"("statut");
CREATE INDEX IF NOT EXISTS idx_stock_poisson_statut ON "StockPoisson"("statut");

-- =====================================================
-- COMMENTAIRES SUR LES TABLES
-- =====================================================

COMMENT ON TABLE "Utilisateur" IS 'Gestion des utilisateurs du système';
COMMENT ON TABLE "TypeBassin" IS 'Types de bassins disponibles';
COMMENT ON TABLE "Bassin" IS 'Bassins d''élevage avec leurs caractéristiques';
COMMENT ON TABLE "Poisson" IS 'Espèces de poissons avec leurs paramètres d''élevage';
COMMENT ON TABLE "CategoriesBudget" IS 'Catégories pour la gestion budgétaire';
COMMENT ON TABLE "Transactions" IS 'Transactions financières du système';
COMMENT ON TABLE "LotPoisson" IS 'Lots de poissons achetés';
COMMENT ON TABLE "BassinPoisson" IS 'Association entre bassins et lots de poissons';
COMMENT ON TABLE "Poste" IS 'Postes de travail dans l''exploitation';
COMMENT ON TABLE "Employe" IS 'Employés de l''exploitation';
COMMENT ON TABLE "HistoriquesSalaire" IS 'Historique des changements de salaires';
COMMENT ON TABLE "TransactionSalaire" IS 'Paiements de salaires';
COMMENT ON TABLE "TypeAliment" IS 'Types d''aliments disponibles';
COMMENT ON TABLE "Aliment" IS 'Aliments spécifiques avec leurs caractéristiques';
COMMENT ON TABLE "PoissonAliment" IS 'Associations entre poissons et aliments';
COMMENT ON TABLE "AlimentQuantite" IS 'Mouvements de quantités d''aliments';
COMMENT ON TABLE "MouvementStockAliment" IS 'Mouvements de stock d''aliments';
COMMENT ON TABLE "MouvementStockMateriel" IS 'Mouvements de stock de matériel';
COMMENT ON TABLE "Materiel" IS 'Matériel et équipements';
COMMENT ON TABLE "PrixVente" IS 'Prix de vente des poissons';
COMMENT ON TABLE "Vente" IS 'Ventes de poissons';
COMMENT ON TABLE "VenteDetail" IS 'Détails des ventes';
COMMENT ON TABLE "VenteBassin" IS 'Ventes directes depuis les bassins';
COMMENT ON TABLE "StockPoisson" IS 'Stock de poissons en entrepôt';
COMMENT ON TABLE "SuivieAliment" IS 'Suivi de l''alimentation';
COMMENT ON TABLE "SuivieBassin" IS 'Suivi des paramètres des bassins';
COMMENT ON TABLE "Parametre" IS 'Paramètres configurables du système';

-- =====================================================
-- FIN DU SCRIPT
-- =====================================================

SELECT 'Script d''installation des tables terminé avec succès !' AS message; 