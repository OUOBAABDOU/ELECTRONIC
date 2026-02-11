# Cahier des charges — Application de gestion de commerce universelle

## 1) Contexte et objectif
Cette application vise à aider un commerçant à piloter son activité au quotidien (ventes, stock, dépenses, bénéfices, clients), en mode **100% hors ligne** dans un premier temps.

Le produit est pensé pour être:
- **Universel** (utilisable dans tout type de commerce)
- **Complet dès la V1**
- **Disponible sur mobile et desktop**
- **Fiable même avec une connexion instable**

## 2) Portée du projet

### 2.1 Plateformes cibles
- Android (priorité mobile)
- Windows / Linux (desktop)

### 2.2 Stack technique retenue
- **Flutter 3+** (interface unique mobile + desktop)
- **SQLite** (persistance locale)
- Gestion d’état: Riverpod (ou Provider)
- Architecture: Clean Architecture (Domain / Data / Presentation)

## 3) Profils utilisateurs et rôles

### 3.1 Administrateur (propriétaire)
- Configure l’application
- Gère les utilisateurs vendeurs
- Accès complet aux rapports et paramètres

### 3.2 Vendeur
- Effectue des ventes
- Consulte produits, stock, clients
- Droits limités selon la configuration admin

## 4) Fonctionnalités détaillées

## 4.1 Authentification et sécurité
- Connexion par code PIN ou mot de passe
- Rôles (admin, vendeur)
- Journal des connexions
- Chiffrement du PIN (hash)

## 4.2 Produits et services
- Création / modification / suppression d’articles
- Catégories dynamiques
- Produits avec stock et services sans stock
- Prix d’achat, prix de vente, marge calculée
- Stock minimum et alertes de seuil
- Code article / code-barres (préparation future)

## 4.3 Caisse et ventes
- Écran de vente rapide (mode POS)
- Ajout de plusieurs lignes de produits
- Gestion des remises (% ou montant)
- Modes de paiement: cash, mobile money, mixte
- Annulation et retour produit
- Historique détaillé des ventes
- Génération de reçu (impression optionnelle)

## 4.4 Clients et crédits
- Fiche client (nom, téléphone, notes)
- Historique d’achat
- Gestion des crédits / dettes
- Règlement partiel ou total

## 4.5 Dépenses et charges
- Enregistrement des dépenses fixes / variables
- Catégorisation des charges
- Impact automatique sur le bénéfice

## 4.6 Tableau de bord
- Chiffre d’affaires (jour, semaine, mois)
- Bénéfice réel
- Top produits
- Alertes (stock faible, dettes clients)

## 4.7 Rapports et exports
- Rapports: ventes, bénéfices, stock, dépenses
- Export PDF / Excel
- Filtrage par période

## 4.8 Paramètres
- Informations commerce
- Devise (FCFA, etc.)
- Thème clair / sombre
- Sauvegarde et restauration locale

## 5) Règles métier clés
- Le stock diminue automatiquement après validation de vente
- Un service n’affecte pas le stock
- Bénéfice = ventes − coût marchandises − dépenses
- Crédit client: solde positif = dette du client envers le commerce
- Alerte visuelle quand stock <= stock minimum

## 6) Modèle de données SQLite (proposition)

### 6.1 users
- id (PK)
- username
- role
- pin_hash
- created_at

### 6.2 categories
- id (PK)
- name
- created_at

### 6.3 products
- id (PK)
- name
- category_id (FK categories)
- cost_price
- sale_price
- stock
- min_stock
- is_service (bool)
- barcode (nullable)
- created_at

### 6.4 sales
- id (PK)
- date
- subtotal
- discount_type
- discount_value
- total
- payment_method
- paid_amount
- change_amount
- user_id (FK users)
- client_id (FK clients, nullable)

### 6.5 sale_items
- id (PK)
- sale_id (FK sales)
- product_id (FK products)
- quantity
- unit_price
- line_total

### 6.6 clients
- id (PK)
- name
- phone
- balance
- created_at

### 6.7 client_transactions
- id (PK)
- client_id (FK clients)
- sale_id (FK sales, nullable)
- type (debt_payment, new_debt, adjustment)
- amount
- date

### 6.8 expenses
- id (PK)
- label
- category
- amount
- date
- note

### 6.9 stock_movements
- id (PK)
- product_id (FK products)
- type (sale, return, adjustment, restock)
- quantity
- reason
- date
- user_id (FK users)

## 7) Architecture Flutter proposée

```text
lib/
├── core/
│   ├── database/
│   │   ├── app_database.dart
│   │   ├── migrations/
│   │   └── dao/
│   ├── theme/
│   ├── routing/
│   └── utils/
├── features/
│   ├── auth/
│   ├── products/
│   ├── sales/
│   ├── clients/
│   ├── expenses/
│   ├── reports/
│   └── dashboard/
├── shared/
│   ├── widgets/
│   ├── models/
│   └── constants/
└── main.dart
```

## 8) Écrans principaux (V1 complète)
- Login
- Tableau de bord
- Produits (liste + formulaire)
- Caisse (POS)
- Historique ventes
- Clients
- Dépenses
- Rapports
- Paramètres
- Sauvegarde / restauration

## 9) Exigences non fonctionnelles
- Temps d’ouverture app < 3 secondes sur matériel standard
- Action de vente validée en < 500 ms (hors impression)
- Fonctionnement hors ligne complet
- Interface lisible sur petits écrans
- Données locales sauvegardées de façon robuste

## 10) Plan d’implémentation recommandé

### Phase 1 — Fondations
- Setup Flutter multi-plateforme
- SQLite + migrations
- Auth + rôles
- Module produits

### Phase 2 — Caisse
- Écran vente rapide
- Gestion stock automatique
- Historique ventes
- Reçus simples

### Phase 3 — Finance
- Dépenses
- Calcul bénéfices
- Dashboard
- Clients et crédits

### Phase 4 — Rapports & fiabilité
- Exports PDF/Excel
- Sauvegarde/restauration
- Journalisation et audit léger

## 11) Critères d’acceptation (exemples)
1. Une vente multi-produit met à jour stock et historique sans erreur.
2. Une dépense impacte le bénéfice affiché dans le dashboard.
3. Un client à crédit peut effectuer un règlement partiel.
4. L’application redémarre et retrouve toutes les données locales.
5. Un utilisateur vendeur ne peut pas accéder aux paramètres admin.

## 12) Évolutions futures
- Synchronisation cloud multi-boutiques
- Scanner code-barres avancé
- Gestion fournisseurs / achats
- Module commandes en ligne (hybride)
