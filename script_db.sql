-- ============================================
-- SCHEMA COMPLET - GESTION AQUACULTURE AVEC AUTHENTIFICATION
-- ============================================

-- ============================================
-- SECTION 1: AUTHENTIFICATION ET UTILISATEURS
-- ============================================

-- Comptes utilisateurs (2 comptes globaux)
Table Utilisateur {
  id integer [primary key]
  username varchar(50) [unique]  -- "admin", "utilisateur" 
  password_hash varchar(255)     -- Hash du mot de passe
  role ENUM('admin', 'utilisateur')     -- Référence vers Role_Utilisateur
  actif boolean DEFAULT true
  date_creation date
  derniere_connexion datetime
}

-- ============================================
-- SECTION 2: GESTION DES BASSINS ET TYPES
-- ============================================

-- Table de référence pour les types de bassins
Table Type_Bassin{
  id integer [primary key]
  libelle varchar(100)      -- Ex: "Bassin d'alevinage", "Bassin de grossissement"
  description varchar(100)  -- Description détaillée du type
}

-- Bassins physiques de l'exploitation
Table Bassin{
  id integer [primary key]
  capacite decimal         -- Capacité en litres ou m³ 
  id_type integer         -- Référence vers Type_Bassin
  date_creation date      -- Date de mise en service
}

-- ============================================
-- SECTION 3: GESTION DES POISSONS ET ALIMENTATION
-- ============================================

-- Espèces de poissons avec leurs paramètres de vie optimaux
Table Poisson{
  id integer [primary key]
  nom_scientifique varchar(100)  -- Ex: "Oreochromis niloticus"
  nom_commun varchar(100)        -- Ex: "Tilapia du Nil"
  temp_min decimal              -- Température minimale (°C)
  temp_max decimal              -- Température maximale (°C)
  ph_min decimal                -- pH minimal
  ph_max decimal                -- pH maximal
  oxy_min decimal               -- Oxygène minimal (mg/L)
  oxy_max decimal               -- Oxygène maximal (mg/L)
  croissance_moyenne_journaliere decimal            -- Taux de croissance moyen
  croissance_max decimal        -- Croissance maximale (finale)
  quantite_aliment decimal      -- Quantité d'aliment recommandée par kg de poisson
  taux_mortalite_base decimal   -- Taux de mortalité de base pour l'espèce (%)
  espace_occupe decimal         -- Espace occupé par individu (en litres ou m³)
}

-- Classification des types d'aliments
Table Type_Aliment{
  id integer [primary key]
  libelle varchar(100)     -- Ex: "Granulés", "Aliment vivant", "Complément"
}

-- Références des aliments disponibles
Table Aliment{
  id integer [primary key]
  libelle varchar(100)     -- Ex: "Granulés croissance 3mm", "Artémias séchées"
  seuil_kg decimal
}

-- Association entre poissons et aliments compatibles
Table Poisson_Aliment{
  id integer [primary key]
  id_poisson integer      -- Référence vers Poisson
  id_aliment integer      -- Référence vers Aliment
  id_type integer         -- Référence vers Type_Aliment
}

-- ============================================
-- SECTION 4: GESTION DES LOTS ET POPULATIONS
-- ============================================

-- Table Lot_Poisson avec lien financier
Table Lot_Poisson{
  id integer [primary key]
  id_poisson integer              -- Espèce du lot
  quantite_initiale integer       -- Nombre initial d'individus
  quantite_vendue_directe integer -- Vendus directement du bassin
  quantite_actuelle integer       -- Nombre actuel (après mortalité)
  poids_unitaire_initial decimal  -- Poids initial par individu
  date_creation date              -- Date d'achat/création du lot
  prix_achat_total decimal        -- Prix total payé pour ce lot
  id_transaction integer          -- Lien vers la transaction financière
}

-- Association entre bassins et lots
Table Bassin_Poisson{
  id integer [primary key]
  id_lot_poisson integer  -- Lot concerné
  id_bassin integer       -- Bassin d'accueil
  date_debut date         -- Date de mise en bassin
  date_fin date           -- Date de sortie du bassin (NULL si encore présent)
  statut ENUM('actif', 'stocke', 'vendu','partiellement_vendu','transfere')  -- Statut du lot
}

-- Création de la table Stock_Poisson
CREATE TABLE "Stock_Poisson" (
    "id" serial PRIMARY KEY,
    "id_bassin_poisson" integer NOT NULL,
    "poids_total" decimal(10,2) NOT NULL,
    "date_stockage" date NOT NULL,
    "taux_mortalite_final" decimal(5,2) NOT NULL,
    CONSTRAINT "Stock_Poisson_id_bassin_poisson_fkey" 
        FOREIGN KEY ("id_bassin_poisson") REFERENCES "Bassin_Poisson"("id") ON DELETE CASCADE
);

-- Index pour optimiser les requêtes FIFO
CREATE INDEX "Stock_Poisson_date_stockage_idx" ON "Stock_Poisson" ("date_stockage");

-- Index pour les jointures
CREATE INDEX "Stock_Poisson_id_bassin_poisson_idx" ON "Stock_Poisson" ("id_bassin_poisson");


-- ============================================
-- SECTION 5: SUIVI ALIMENTAIRE AVEC TRAÇABILITÉ
-- ============================================

-- Enregistrement des séances de nourrissage
Table Suivie_Aliment{
  id integer [primary key]
  id_bassin_poisson integer       -- Référence vers Bassin_Poisson
  date date                       -- Date du nourrissage
  id_mouvement_stock_aliment integer -- Lien vers la sortie de stock
  id_employe integer              -- NOUVEAU: Employé responsable du suivi
}

-- Détail des quantités distribuées par type d'aliment
Table Aliment_Quantite{
  id integer [primary key]
  quantite_aliment decimal     -- Quantité distribuée
  id_aliment integer          -- Type d'aliment utilisé
  id_suivie_aliment integer   -- Référence vers Suivie_Aliment
}

-- ============================================
-- SECTION 6: SUIVI DES PARAMÈTRES AVEC TRAÇABILITÉ
-- ============================================
___________changement Mortalité
-- Mesures des paramètres de qualité de l'eau
Table Suivie_Bassin{
  id integer [primary key]
  id_bassin_poisson integer       -- Bassin concerné
  temp decimal                    -- Température mesurée (°C)
  ph decimal                      -- pH mesuré
  oxygene decimal                 -- Oxygène dissous (mg/L)
  date date                       -- Date de la mesure
  poids_unitaire_reel decimal     -- Poids unitaire pesé 
  poids_unitaire_estime decimal   -- Poids unitaire estimé
  Nombre_Mort decimal            -- Nombre de poissons morts
  id_employe integer              -- NOUVEAU: Employé responsable du suivi
}

-- ============================================
-- SECTION 7: GESTION DES STOCKS AVEC VALIDATION
-- ============================================

-- Mouvements de stock avec système de validation
Table Mouvement_Stock_Aliment{
  id integer [primary key]
  id_aliment integer              -- Aliment concerné
  quantite_aliment decimal        -- Quantité en mouvement
  date date                       -- Date du mouvement
  type_mouvement ENUM('entree', 'sortie')  -- Type: achat ou consommation
  prix_total decimal              -- Prix total du mouvement
  id_transaction integer          -- Lien vers transaction financière
  -- NOUVEAU: Système de validation
  statut ENUM('en_attente', 'valide', 'rejete') DEFAULT 'en_attente'
  id_employe_demandeur integer    -- Employé qui fait la demande
  date_demande datetime           -- Date/heure de la demande
  date_validation datetime        -- Date/heure de validation
}

-- ============================================
-- SECTION 8: GESTION DES MATÉRIELS
-- ============================================

-- Référentiel des matériels et équipements
Table Materiel{
  id integer [primary key]
  libelle varchar(100)        -- Ex: "Pompe à air 50L/min", "Filtre UV 36W"
  description varchar(255)    -- Description détaillée
  unite varchar(20)          -- Unité de mesure: "pièce", "mètre", "kg"
  stock_min decimal          -- Seuil d'alerte pour réapprovisionnement
}

-- Mouvements de stock pour les matériels
Table Mouvement_Stock_Materiel{
  id integer [primary key]
  id_materiel integer         -- Matériel concerné
  quantite decimal           -- Quantité entrée/sortie
  prix_total decimal         -- Prix total du mouvement
  date date                  -- Date du mouvement
  type_mouvement ENUM('entree', 'sortie')  -- Achat ou utilisation/perte
  id_transaction integer     -- Lien vers transaction financière
}

-- ============================================
-- SECTION 9: GESTION DU PERSONNEL AVEC CODE
-- ============================================

-- Définition des postes de travail
Table Poste {
  id integer [primary key]
  libelle varchar(100)        -- Ex: "Technicien aquacole", "Responsable production"
  description varchar(100)    -- Missions du poste
  salaire_base decimal       -- Salaire de base du poste
}

-- Registre des employés avec code unique
Table Employe {
  id integer [primary key]
  nom varchar(100)           -- Nom complet de l'employé
  code varchar(20) [unique]  -- MODIFIÉ: Code unique de l'employé (obligatoire)
  date_embauche date         -- Date d'embauche
  poste_id integer          -- Poste occupé
  actif boolean DEFAULT true -- Employé actif ou parti
}

-- Historique des évolutions de salaires
Table Historique_Salaire {
  id integer [primary key]
  employe_id integer        -- Employé concerné
  date date                 -- Date de changement
  salaire decimal           -- Nouveau salaire
}

-- ============================================
-- SECTION 10: STOCKAGE ET VENTES
-- ============================================

-- Prix de vente par espèce
Table Prix_Vente {
  id integer [primary key]
  id_poisson integer          -- Espèce concernée
  prix_kg decimal             -- Prix par kilogramme en Ariary
  date_debut date             -- Date de début de validité du prix
  date_fin date               -- Date de fin de validité (NULL si toujours valide)
}

-- Stock de poissons prêts à la vente
Table Stock_Poisson {
  id integer [primary key]
  id_bassin_poisson integer    -- Quel bassin d'origine
  poids_total decimal          -- TOTAL en grammes stocké
  date_stockage date           -- Pour le FIFO
  taux_mortalite_final decimal -- Résultat du calcul de mortalité
}

-- Ventes directes depuis un bassin
Table Vente_Bassin {
  id integer [primary key]
  id_vente integer              -- Référence vers Vente
  id_bassin_poisson integer     -- Bassin source
  quantite_vendue integer       -- Nombre d'individus vendus
  poids_unitaire_vente decimal  -- Poids unitaire au moment de la vente
  poids_total_vendu decimal     -- Poids total vendu
  prix_kg decimal               -- Prix au kg appliqué
  prix_total decimal            -- Prix total de cette ligne
}

-- Ventes (sorties FIFO)
Table Vente_Detail {
  id integer [primary key]
  id_vente integer
  id_stock_poisson integer    -- Quel stock utilisé
  poids_utilise decimal       -- Poids pris de ce stock
  prix_kg decimal
  prix_total decimal
}

-- En-tête des ventes
Table Vente {
  id integer [primary key]
  client_nom varchar(100)     -- Nom du client
  client_telephone varchar(20) -- Téléphone du client
  client_adresse varchar(255) -- Adresse du client
  date_vente date             -- Date de la vente
  poids_total_vendu decimal   -- Poids total vendu (en g)
  prix_total decimal          -- Prix total de la vente
  type_vente ENUM('stock', 'bassin')  -- Type de vente
  id_transaction integer      -- Lien vers transaction financière
}

-- ============================================
-- SECTION 11: GESTION FINANCIÈRE
-- ============================================

-- Catégories comptables
Table Categories_Budget {
  id integer [primary key]
  libelle varchar(100)      -- Ex: "Aliments", "Matériel", "Salaires", "Vente poissons"
  type ENUM('gain', 'depense')  -- Classification gain/dépense
}

-- Registre de toutes les transactions financières
Table Transactions {
  id integer [primary key]
  categorie_id integer      -- Catégorie de la transaction
  montant decimal          -- Montant de la transaction
  date date                -- Date de la transaction
  description varchar(255) -- Description libre
}

-- Détail des paiements de salaires
Table Transaction_Salaire{
  id integer [primary key]
  id_transaction integer   -- Référence vers transaction globale
  id_employe integer       -- Employé payé
  salaire_verse decimal    -- Montant versé à cet employé
  date date               -- Date de paie
}

-- ============================================
-- RELATIONS ENTRE TABLES
-- ============================================

-- Relations authentification
Ref: Utilisateur.role_id > Role_Utilisateur.id

-- Relations bassins et types
Ref: Bassin.id_type > Type_Bassin.id

-- Relations poissons et alimentation
Ref: Poisson_Aliment.id_type > Type_Aliment.id
Ref: Poisson_Aliment.id_aliment > Aliment.id
Ref: Poisson_Aliment.id_poisson > Poisson.id

-- Relations lots et populations
Ref: Lot_Poisson.id_poisson > Poisson.id
Ref: Bassin_Poisson.id_bassin > Bassin.id
Ref: Bassin_Poisson.id_lot_poisson > Lot_Poisson.id

-- Relations suivi alimentaire avec traçabilité
Ref: Suivie_Aliment.id_bassin_poisson > Bassin_Poisson.id
Ref: Suivie_Aliment.id_mouvement_stock_aliment > Mouvement_Stock_Aliment.id
Ref: Suivie_Aliment.id_employe > Employe.id
Ref: Aliment_Quantite.id_suivie_aliment > Suivie_Aliment.id
Ref: Aliment_Quantite.id_aliment > Aliment.id

-- Relations suivi bassin avec traçabilité
Ref: Suivie_Bassin.id_bassin_poisson > Bassin_Poisson.id
Ref: Suivie_Bassin.id_employe > Employe.id

-- Relations stocks alimentaires avec validation
Ref: Mouvement_Stock_Aliment.id_aliment > Aliment.id
Ref: Mouvement_Stock_Aliment.id_transaction > Transactions.id
Ref: Mouvement_Stock_Aliment.id_employe_demandeur > Employe.id
Ref: Mouvement_Stock_Aliment.id_utilisateur_validateur > Utilisateur.id

-- Relations stocks matériels
Ref: Mouvement_Stock_Materiel.id_materiel > Materiel.id
Ref: Mouvement_Stock_Materiel.id_transaction > Transactions.id

-- Relations personnel
Ref: Employe.poste_id > Poste.id
Ref: Historique_Salaire.employe_id > Employe.id

-- Relations ventes et stocks
Ref: Prix_Vente.id_poisson > Poisson.id
Ref: Stock_Poisson.id_bassin_poisson > Bassin_Poisson.id
Ref: Vente.id_transaction > Transactions.id
Ref: Vente_Detail.id_vente > Vente.id
Ref: Vente_Detail.id_stock_poisson > Stock_Poisson.id
Ref: Lot_Poisson.id_transaction > Transactions.id
Ref: Vente_Bassin.id_vente > Vente.id
Ref: Vente_Bassin.id_bassin_poisson > Bassin_Poisson.id

-- Relations financières
Ref: Transactions.categorie_id > Categories_Budget.id
Ref: Transaction_Salaire.id_transaction > Transactions.id
Ref: Transaction_Salaire.id_employe > Employe.id