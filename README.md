# Groupe OLOUSTREAM — Site web institutionnel

Site du **Groupe OLOUSTREAM**, écosystème africain de solutions audiovisuelles, digitales, médiatiques, sécuritaires et de formation.

- **OLOUSTREAM** : production audiovisuelle et diffusion numérique
- **LA GAZELLE** : communication digitale, marketing et éditions
- **WADJO TV** : média digital et WebTV à impact
- **SENTRIO** : sécurité et infrastructures intelligentes
- **EXPERTIA ACADEMY** : formation professionnelle

## Technologies

- Django 6 (Python 3.12+), SQLite en développement, PostgreSQL possible en production
- HTML, CSS (une seule feuille, `static/css/main.css`) et JavaScript sans dépendance (`static/js/main.js`)
- Bootstrap Icons, polices Inter et Montserrat
- WhiteNoise pour les fichiers statiques, CKEditor pour les contenus riches de l'admin

## Installation locale

```bash
python3 -m venv venv
source venv/bin/activate          # Windows : venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # puis adapter les valeurs (DEBUG=True en local)
python manage.py migrate
python manage.py createsuperuser
python manage.py initialiser_site # pôles, services, catégories, coordonnées, logos partenaires
python manage.py runserver
```

- Site : http://127.0.0.1:8000
- Administration : http://127.0.0.1:8000/admin

> Le fichier `.env` est obligatoire : sans `DEBUG=True`, le site refuse de démarrer sans `SECRET_KEY`.

### Commande `initialiser_site`

Elle peut être relancée sans risque (mise à jour, pas de doublons). Elle crée ou met à jour :
la fiche « Informations Groupe », les chiffres clés, les 5 pôles et leurs services, les catégories
(réalisations, articles, formations) et les 14 logos partenaires fournis dans `static/images/`.

L'option `--exemples` ajoute aussi des **témoignages fictifs** de démonstration : ne pas l'utiliser en production.

## Gérer le contenu (administration)

Toutes les pages publiques sont alimentées par l'administration. Une section sans contenu est simplement masquée,
ou remplacée par un message d'attente sur les pages de liste.

| Contenu | Où il apparaît |
|---|---|
| Informations Groupe (coordonnées, réseaux, textes) | En-tête, pied de page, Contact, Le Groupe, carte |
| Slides Hero | Diaporama de l'accueil (sinon héros par défaut) |
| Pôles et services | Accueil, Nos pôles, pages pôles, menu |
| Réalisations (+ galerie, vidéo) | Accueil (« en vedette »), Réalisations, pages pôles |
| Vidéos Wadjo TV (URL YouTube/Vimeo/Facebook) | Wadjo TV, accueil, page du pôle |
| Articles | Actualités, accueil |
| Formations | Formations (catalogue, inscriptions) |
| Chiffres clés, partenaires, témoignages, équipe | Accueil, Le Groupe, Réalisations |

Les demandes reçues se trouvent dans **Messages de contact**, **Demandes de devis** et **Inscriptions aux formations**,
avec des actions de suivi (lu, traité, archivé). Chaque demande déclenche un e-mail vers `NOTIFICATION_EMAILS`.

Pour une vidéo YouTube, il suffit de coller l'URL : l'identifiant et la miniature sont récupérés automatiquement.

## Fonctionnalités

- Formulaires de **contact**, de **devis** et d'**inscription** : validation, champ piège anti-robots, limitation à
  5 envois par IP toutes les 10 minutes, consentement obligatoire, notification e-mail, page de confirmation
- Filtres et pagination (réalisations par catégorie ou pôle, formations par domaine, format ou niveau, vidéos par programme)
- Recherche dans les formations et les actualités
- Lecteur vidéo en fenêtre modale, visionneuse d'images, partage sur les réseaux sociaux
- Prévisualisation des articles en brouillon pour l'équipe connectée
- SEO : `sitemap.xml`, `robots.txt`, balises Open Graph, URL canoniques
- Accessibilité : navigation au clavier, lien d'évitement, attributs ARIA, respect de « réduire les animations »

## Tests

```bash
python manage.py test
```

## Mise en production

1. `.env` : `DEBUG=False`, une `SECRET_KEY` longue et aléatoire, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`,
   `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend` et les identifiants SMTP, `NOTIFICATION_EMAILS`.
2. `python manage.py migrate && python manage.py collectstatic --noinput`
3. Servir l'application avec un serveur WSGI (gunicorn, uWSGI…) derrière HTTPS.
   Les en-têtes de sécurité (HSTS, cookies sécurisés, redirection HTTPS) s'activent automatiquement quand `DEBUG=False`.
4. **Fichiers téléversés** : configurer le serveur web (Nginx, Apache…) pour servir le dossier `media/` à l'adresse `/media/`.
   Django ne le fait qu'en mode développement.

> Note : `django-ckeditor` embarque CKEditor 4, qui n'est plus maintenu. L'éditeur n'est accessible qu'aux
> administrateurs, mais une migration vers CKEditor 5 est recommandée à terme.

## Structure

```
config/        Configuration Django (settings, urls)
core/          Accueil, Le Groupe, confidentialité, modèles transverses, utilitaires, tests
poles/         Pôles, services, vidéos Wadjo TV
realisations/  Portfolio
actualites/    Articles
formations/    Formations et inscriptions
contact/       Contact et demandes de devis
templates/     Gabarits (includes/ = composants réutilisables)
static/        CSS, JS, images (images/optim = versions WebP optimisées)
```

## Contact

**Groupe OLOUSTREAM** — Ouagadougou, Burkina Faso — contact@groupeoloustream.com

© Groupe OLOUSTREAM. Tous droits réservés.
