# ELECTRONIC

Plateforme de gestion électronique avec authentification utilisateur, messagerie et gestion de services.

## Fonctionnalités

- Authentification utilisateur (inscription, connexion, déconnexion)
- Gestion de profil utilisateur
- Système de messagerie entre utilisateurs
- Gestion des services (CRUD)
- Catégories de services (Formation, Accessoires, Logiciel, Réparation)
- Interface responsive avec Bootstrap 5

## Prérequis

- Python 3.9+
- pip
- PostgreSQL (pour la production)

## Installation

1. **Cloner le dépôt**
   ```bash
   git clone https://github.com/votre-utilisateur/ELECTRONIC.git
   cd ELECTRONIC
   ```

2. **Créer et activer un environnement virtuel**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurer les variables d'environnement**
   Créez un fichier `.env` à la racine du projet avec :
   ```
   DEBUG=True
   SECRET_KEY='votre_clé_secrète_ici'
   DATABASE_URL=sqlite:///db.sqlite3  # Pour le développement
   ALLOWED_HOSTS=localhost,127.0.0.1
   ```

5. **Appliquer les migrations**
   ```bash
   python manage.py migrate
   ```

6. **Créer un superutilisateur**
   ```bash
   python manage.py createsuperuser
   ```

7. **Lancer le serveur de développement**
   ```bash
   python manage.py runserver
   ```

## Déploiement sur Render

1. Créez un compte sur [Render](https://render.com/)
2. Connectez votre dépôt GitHub
3. Créez un nouveau service Web et sélectionnez votre dépôt
4. Configurez les variables d'environnement dans le tableau de bord Render
5. Définissez les commandes de build et de démarrage :
   - Build Command: `./build.sh`
   - Start Command: `gunicorn ELECTRONIC.wsgi:application`

## Structure du projet

```
ELECTRONIC/
├── ELECTRONIC/               # Configuration du projet
├── ELECTRONIC_app/           # Application principale
│   ├── migrations/          # Fichiers de migration
│   ├── static/              # Fichiers statiques
│   ├── templates/           # Templates HTML
│   ├── admin.py            # Configuration de l'admin
│   ├── apps.py             # Configuration de l'application
│   ├── forms.py            # Formulaires
│   ├── models.py           # Modèles de données
│   ├── urls.py             # URLs de l'application
│   └── views.py            # Vues
├── media/                  # Fichiers média uploadés
├── staticfiles/            # Fichiers statiques collectés
├── .env                   # Variables d'environnement (à ne pas versionner)
├── .gitignore
├── build.sh               # Script de build pour le déploiement
├── manage.py
├── Procfile               # Configuration pour le déploiement
├── README.md
├── requirements.txt       # Dépendances Python
└── runtime.txt            # Version de Python
```

## Documentation complémentaire

- [Cahier des charges — Application de gestion de commerce universelle](docs/cahier_des_charges_application_commerce.md)

## Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.
