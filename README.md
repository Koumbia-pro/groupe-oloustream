# 🎬 Groupe OLOUSTREAM - Site Web Institutionnel

Site web institutionnel du **Groupe OLOUSTREAM**, un écosystème africain de solutions audiovisuelles, digitales, médiatiques, sécuritaires et de formation.

![Django](https://img.shields.io/badge/Django-4.2-092E20?style=flat&logo=django)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![License](https://img.shields.io/badge/license-Private-red)

## 🌟 Aperçu du Projet

Le site présente les **5 pôles d'expertise** du groupe :
- 🎥 **OLOUSTREAM** - Production Audiovisuelle & Diffusion Numérique
- 📱 **LA GAZELLE** - Communication Digitale & Marketing
- 📺 **WADJO TV** - Média Digital & WebTV à Impact
- 🛡️ **SENTRIO** - Sécurité & Infrastructures Intelligentes
- 🎓 **EXPERTIA ACADEMY** - Formation Professionnelle

## 🛠️ Technologies Utilisées

- **Backend** : Django 4.2 (Python 3.10+)
- **Frontend** : HTML5, CSS3, JavaScript
- **Base de données** : SQLite (Dev) / PostgreSQL (Prod)
- **Design** : Responsive, Bootstrap Icons
- **Éditeur de contenu** : CKEditor

## 📦 Installation

### Prérequis

- Python 3.10 ou supérieur
- pip
- Git

### Installation locale

1. **Cloner le repository**

\`\`\`bash
git clone https://github.com/VOTRE-USERNAME/groupe-oloustream.git
cd groupe-oloustream
\`\`\`

2. **Créer un environnement virtuel**

\`\`\`bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
\`\`\`

3. **Installer les dépendances**

\`\`\`bash
pip install -r requirements.txt
\`\`\`

4. **Configurer les variables d'environnement**

\`\`\`bash
# Copier le fichier example
cp .env.example .env

# Éditer .env avec vos valeurs
\`\`\`

5. **Appliquer les migrations**

\`\`\`bash
python manage.py migrate
\`\`\`

6. **Créer un superutilisateur**

\`\`\`bash
python manage.py createsuperuser
\`\`\`

7. **Initialiser les données de base**

\`\`\`bash
python manage.py initialiser_site
\`\`\`

8. **Lancer le serveur**

\`\`\`bash
python manage.py runserver
\`\`\`

9. **Ouvrir le navigateur**

- Site : http://127.0.0.1:8000
- Admin : http://127.0.0.1:8000/admin

## 📂 Structure du Projet

\`\`\`
groupe-oloustream/
├── config/                 # Configuration Django
├── core/                   # Application principale (accueil, groupe)
├── poles/                  # Gestion des pôles
├── realisations/           # Portfolio et réalisations
├── actualites/             # Blog et actualités
├── formations/             # Expertia Academy
├── contact/                # Formulaire de contact
├── static/                 # CSS, JS, Images
├── templates/              # Templates HTML
├── media/                  # Fichiers uploadés
├── requirements.txt        # Dépendances Python
├── manage.py              # CLI Django
└── README.md              # Ce fichier
\`\`\`

## 🎨 Pages du Site

- **Accueil** - Vue d'ensemble du groupe
- **Le Groupe** - Histoire, vision, mission
- **Nos Pôles** - 5 pôles d'expertise
- **Réalisations** - Portfolio des projets
- **Wadjo TV** - Média digital du groupe
- **Formations** - Programmes Expertia Academy
- **Actualités** - Blog du groupe
- **Contact** - Formulaire de contact

## 🔐 Administration

L'interface d'administration Django permet de gérer :

- ✅ Contenus des pages
- ✅ Réalisations et portfolio
- ✅ Articles et actualités
- ✅ Formations et inscriptions
- ✅ Messages de contact
- ✅ Chiffres clés et statistiques
- ✅ Partenaires et clients
- ✅ Témoignages

## 📱 Responsive Design

Le site est entièrement responsive et optimisé pour :
- 💻 Desktop (1200px+)
- 📱 Mobile (320px+)
- 📱 Tablette (768px+)

## 🌍 Contact

**Groupe OLOUSTREAM**
- 📍 Riviera 3, Rue des Jardins, Abidjan, Côte d'Ivoire
- 📞 +225 27 22 49 24 62
- ✉️ contact@groupeoloustream.com
- 🌐 [www.groupeoloustream.com](https://www.groupeoloustream.com)

## 📄 Licence

© 2024 Groupe OLOUSTREAM. Tous droits réservés.

---

Développé avec ❤️ pour le Groupe OLOUSTREAM