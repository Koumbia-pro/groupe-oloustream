"""
Contenu d'EXEMPLE pour tester le site en local.

    python manage.py charger_exemples              # ajoute les exemples
    python manage.py charger_exemples --supprimer  # retire tous les exemples

Tous les éléments créés sont repérables (slug « exemple-… », e-mails
@example.com, mention « exemple ») afin d'être supprimés sans toucher
au vrai contenu. La commande refuse de s'exécuter si DEBUG=False.
"""

from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from actualites.models import Article, CategorieArticle
from contact.models import DemandeDevis, MessageContact
from core.models import MembreEquipe, TemoignageClient
from formations.models import CategorieFormation, Formation, InscriptionFormation
from poles.models import Pole, VideoWadjoTV
from realisations.models import CategorieRealisation, ImageRealisation, Realisation

PREFIXE = 'exemple-'
MARQUE = '(exemple)'
IMAGES = Path(settings.BASE_DIR) / 'static' / 'images'


def image(nom):
    """Fichier image prêt à enregistrer dans un ImageField."""
    if '/' in nom:
        chemin = IMAGES / nom
    else:
        chemin = IMAGES / 'optim' / f'{nom}-1600.webp'
    return ContentFile(chemin.read_bytes(), name=f'{PREFIXE}{chemin.name}')


REALISATIONS = [
    {
        'slug': 'captation-forum-jeunesse', 'titre': 'Captation et live du Forum national de la jeunesse',
        'client': 'Ministère de la Jeunesse (exemple)', 'pole': 'oloustream', 'categorie': 'audiovisuel-live',
        'image': 'conference', 'annee': 2025, 'lieu': 'Ouagadougou',
        'court': 'Dispositif 4 caméras, régie mobile et diffusion simultanée sur YouTube et Facebook pendant trois jours.',
        'long': '<p>Couverture complète de l’événement : captation multicaméras, habillage graphique, '
                'interviews en marge des panels et diffusion en direct.</p><ul><li>4 caméras et une régie mobile</li>'
                '<li>Diffusion simultanée sur deux plateformes</li><li>Montage d’un film de synthèse en 48 h</li></ul>',
        'resultat': 'Plus de 3 jours de direct sans interruption et un film de synthèse livré en 48 heures.',
        'video': 'https://www.youtube.com/watch?v=jNQXAC9IVRw', 'galerie': ['regie', 'scene'], 'vedette': True,
    },
    {
        'slug': 'gala-entreprises', 'titre': 'Production technique du Gala des entreprises',
        'client': 'Chambre de commerce (exemple)', 'pole': 'oloustream', 'categorie': 'evenementiel',
        'image': 'scene', 'annee': 2025, 'lieu': 'Bobo-Dioulasso',
        'court': 'Son, lumière, écrans LED, captation et diffusion d’une soirée de remise de prix.',
        'long': '<p>Conception technique de la soirée, de la scénographie lumière jusqu’à la diffusion en direct.</p>',
        'resultat': '', 'video': '', 'galerie': ['conference'], 'vedette': True,
    },
    {
        'slug': 'campagne-digitale-lancement', 'titre': 'Campagne digitale de lancement de marque',
        'client': 'Marque agroalimentaire (exemple)', 'pole': 'lagazelle', 'categorie': 'communication-digitale',
        'image': 'digital', 'annee': 2024, 'lieu': 'Burkina Faso',
        'court': 'Stratégie social media, création de contenus et campagnes sponsorisées sur trois mois.',
        'long': '<p>Accompagnement complet du lancement : plateforme de marque, calendrier éditorial, '
                'production de visuels et de vidéos courtes, gestion des campagnes.</p>',
        'resultat': 'Audience multipliée par 4 sur les réseaux sociaux en trois mois.', 'video': '',
        'galerie': [], 'vedette': True,
    },
    {
        'slug': 'videosurveillance-siege', 'titre': 'Vidéosurveillance intelligente d’un siège social',
        'client': 'Institution financière (exemple)', 'pole': 'sentrio', 'categorie': 'securite-installation',
        'image': 'datacenter', 'annee': 2024, 'lieu': 'Ouagadougou',
        'court': 'Installation de caméras IP, contrôle d’accès par badge et supervision centralisée.',
        'long': '<p>Audit du site, conception du réseau, installation et formation des équipes de sécurité.</p>',
        'resultat': '', 'video': '', 'galerie': ['datacenter'], 'vedette': False,
    },
    {
        'slug': 'documentaire-agriculture', 'titre': 'Documentaire : innover dans l’agriculture',
        'client': 'ONG partenaire (exemple)', 'pole': 'oloustream', 'categorie': 'documentaire',
        'image': 'drone', 'annee': 2024, 'lieu': 'Région des Hauts-Bassins',
        'court': 'Documentaire de 26 minutes tourné sur le terrain, avec prises de vue aériennes.',
        'long': '<p>Écriture, tournage en zone rurale, prises de vue par drone et postproduction.</p>',
        'resultat': '', 'video': 'https://www.youtube.com/watch?v=9bZkp7q19f0', 'galerie': ['drone'], 'vedette': True,
    },
    {
        'slug': 'formation-jeunes-audiovisuel', 'titre': 'Programme de formation de 50 jeunes à l’audiovisuel',
        'client': 'Programme d’insertion (exemple)', 'pole': 'expertia', 'categorie': 'formation',
        'image': 'atelier', 'annee': 2023, 'lieu': 'Ouagadougou',
        'court': 'Six semaines de formation pratique : prise de vue, montage, son et diffusion en direct.',
        'long': '<p>Un parcours intensif conclu par la production d’une émission par les apprenants.</p>',
        'resultat': '', 'video': '', 'galerie': ['diplomes'], 'vedette': True,
    },
]

VIDEOS = [
    ('Entrepreneuriat des jeunes : ils ont osé', 'portrait', 'https://www.youtube.com/watch?v=jNQXAC9IVRw', '12:46', True),
    ('Innovation : le numérique au service des territoires', 'reportage', 'https://youtu.be/9bZkp7q19f0', '15:30', False),
    ('Leadership féminin : trois parcours inspirants', 'jeunesse', 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', '18:05', False),
    ('Environnement : agir aujourd’hui pour demain', 'capsule', 'https://www.youtube.com/watch?v=jNQXAC9IVRw', '04:12', False),
    ('Grand entretien : bâtir une industrie créative', 'interview', 'https://youtu.be/9bZkp7q19f0', '32:10', False),
    ('Émission spéciale : la nuit des talents', 'emission', 'https://vimeo.com/76979871', '45:00', False),
]

ARTICLES = [
    ('production-forum-jeunesse', 'OLOUSTREAM assure la production du Forum national de la jeunesse', 'live-streaming-audiovisuel', 'conference', True),
    ('nouvelle-session-expertia', 'EXPERTIA ACADEMY ouvre une nouvelle session de formation en audiovisuel', 'formation-metiers', 'diplomes', False),
    ('wadjo-nouvelle-emission', 'WADJO TV lance une émission dédiée aux solutions africaines innovantes', 'wadjo-tv', 'scene', False),
    ('securite-evenementielle', 'SENTRIO sécurise un grand rassemblement culturel', 'securite-intelligente', 'datacenter', False),
    ('gazelle-atelier-marques', 'LA GAZELLE organise un atelier sur l’image de marque en ligne', 'communication-digitale', 'digital', False),
]

FORMATIONS = [
    ('realisation-audiovisuelle', 'Réalisation audiovisuelle', 'audiovisuel-production', '3 mois', 'debutant', 'presentiel', 350000, 600000, True, 'disponible', True),
    ('montage-video', 'Montage vidéo professionnel', 'audiovisuel-production', '6 semaines', 'intermediaire', 'hybride', 200000, 350000, True, 'disponible', True),
    ('live-streaming-regie', 'Live streaming et régie', 'audiovisuel-production', '2 semaines', 'intermediaire', 'presentiel', 150000, None, False, 'disponible', True),
    ('community-management', 'Community management', 'communication-digitale', '1 mois', 'tous', 'enligne', 100000, 180000, False, 'disponible', False),
    ('creation-contenus-mobile', 'Créer des contenus avec son smartphone', 'creation-contenus', '5 jours', 'debutant', 'presentiel', None, None, False, 'complet', False),
    ('site-web-entrepreneur', 'Créer le site web de son activité', 'developpement-web', '3 semaines', 'debutant', 'enligne', 120000, None, False, 'bientot', False),
]


class Command(BaseCommand):
    help = "Ajoute (ou retire avec --supprimer) du contenu d'EXEMPLE pour tester le site."

    def add_arguments(self, parser):
        parser.add_argument('--supprimer', action='store_true', help='Retire tous les exemples.')
        parser.add_argument('--force', action='store_true', help='Autorise l’exécution avec DEBUG=False.')

    def handle(self, *args, **options):
        if not settings.DEBUG and not options['force']:
            raise CommandError('Refusé : DEBUG=False (production ?). Utilisez --force si vous êtes sûr.')
        with transaction.atomic():
            self.supprimer()
            if options['supprimer']:
                self.stdout.write(self.style.SUCCESS('🧹 Tous les exemples ont été retirés.'))
                return
            if not Pole.objects.exists():
                raise CommandError('Lancez d’abord : python manage.py initialiser_site')
            self.realisations()
            self.videos()
            self.articles()
            self.formations()
            self.temoignages_et_equipe()
            self.demandes()
        self.stdout.write(self.style.SUCCESS(
            '\n✅ Exemples ajoutés. Pour les retirer : python manage.py charger_exemples --supprimer'
        ))

    # ------------------------------------------------------------------
    def supprimer(self):
        Realisation.objects.filter(slug__startswith=PREFIXE).delete()
        VideoWadjoTV.objects.filter(description__contains=MARQUE).delete()
        Article.objects.filter(slug__startswith=PREFIXE).delete()
        Formation.objects.filter(slug__startswith=PREFIXE).delete()  # inscriptions en cascade
        TemoignageClient.objects.filter(poste__contains=MARQUE).delete()
        MembreEquipe.objects.filter(bio__contains=MARQUE).delete()
        MessageContact.objects.filter(email__endswith='@example.com').delete()
        DemandeDevis.objects.filter(email__endswith='@example.com').delete()

    def realisations(self):
        for r in REALISATIONS:
            obj = Realisation(
                slug=PREFIXE + r['slug'], titre=r['titre'], client=r['client'],
                pole=Pole.objects.filter(code=r['pole']).first(),
                categorie=CategorieRealisation.objects.filter(slug=r['categorie']).first(),
                description_courte=r['court'], description_longue=r['long'], resultat=r['resultat'],
                url_video=r['video'] or None, annee=r['annee'], lieu=r['lieu'], en_vedette=r['vedette'],
                image_principale=image(r['image']),
            )
            obj.save()
            for ordre, nom in enumerate(r['galerie'], start=1):
                ImageRealisation.objects.create(
                    realisation=obj, image=image(nom), legende=f'Illustration {ordre}', ordre=ordre,
                )
        self.stdout.write(f'   ✅ {len(REALISATIONS)} réalisations')

    def videos(self):
        aujourd_hui = timezone.localdate()
        for i, (titre, categorie, url, duree, vedette) in enumerate(VIDEOS):
            v = VideoWadjoTV.objects.create(
                titre=titre, categorie=categorie, url_video=url, duree=duree, en_vedette=vedette,
                type_video='vimeo' if 'vimeo' in url else 'youtube',
                description=f'Vidéo de démonstration {MARQUE} : remplacez-la par une vraie vidéo Wadjo TV.',
            )
            VideoWadjoTV.objects.filter(pk=v.pk).update(date_publication=aujourd_hui - timedelta(days=4 * i))
        self.stdout.write(f'   ✅ {len(VIDEOS)} vidéos Wadjo TV')

    def articles(self):
        maintenant = timezone.now()
        for i, (slug, titre, categorie, img, vedette) in enumerate(ARTICLES):
            a = Article.objects.create(
                slug=PREFIXE + slug, titre=titre, statut='publie', en_vedette=vedette,
                categorie=CategorieArticle.objects.filter(slug=categorie).first(),
                resume=f'{titre}. Article de démonstration {MARQUE} pour tester la mise en page des actualités.',
                contenu=(
                    '<p>Ceci est un <strong>article d’exemple</strong>. Il montre la mise en forme '
                    'des contenus rédigés dans l’administration.</p>'
                    '<h2>Un intertitre</h2><p>Les paragraphes, listes et citations sont stylés automatiquement :</p>'
                    '<ul><li>une liste à puces ;</li><li>des liens et du texte en <em>italique</em> ;</li>'
                    '<li>des images insérées depuis l’éditeur.</li></ul>'
                    '<blockquote>Une citation mise en valeur.</blockquote>'
                ),
                image_principale=image(img),
            )
            Article.objects.filter(pk=a.pk).update(date_publication=maintenant - timedelta(days=6 * i))
        self.stdout.write(f'   ✅ {len(ARTICLES)} articles')

    def formations(self):
        for i, (slug, titre, cat, duree, niveau, fmt, prix, prix_ent, certif, statut, vedette) in enumerate(FORMATIONS):
            Formation.objects.create(
                slug=PREFIXE + slug, titre=titre, duree=duree, niveau=niveau, format_formation=fmt,
                categorie=CategorieFormation.objects.filter(slug=cat).first(),
                prix=prix, prix_entreprise=prix_ent, certifiante=certif,
                certificat_description='Attestation de compétences' if certif else '',
                statut=statut, en_vedette=vedette, ordre=i,
                description_courte=f'Formation de démonstration {MARQUE} : {titre.lower()}, avec une pédagogie 100 % pratique.',
                description_longue='<p>Une formation orientée métier, animée par des professionnels en activité.</p>',
                objectifs='<ul><li>Maîtriser les bases du métier</li><li>Réaliser un projet complet</li>'
                          '<li>Constituer un premier portfolio</li></ul>',
                programme='<ol><li>Fondamentaux</li><li>Ateliers pratiques</li><li>Projet de fin de formation</li></ol>',
                public_cible='Jeunes diplômés, professionnels en reconversion, entrepreneurs.',
                prerequis='Aucun prérequis technique.' if niveau == 'debutant' else 'Connaître les bases du domaine.',
                image=image(['atelier', 'regie', 'podcast', 'digital', 'diplomes', 'groupe-studio'][i]),
            )
        self.stdout.write(f'   ✅ {len(FORMATIONS)} formations')

    def temoignages_et_equipe(self):
        temoignages = [
            ('Directrice de la communication', 'Une équipe réactive, à l’écoute et très professionnelle. Le direct s’est déroulé sans le moindre incident.', 5),
            ('Responsable de programme', 'Un accompagnement de bout en bout, du conseil jusqu’à la diffusion. Nous referons appel à eux.', 5),
            ('Entrepreneur', 'Mon passage sur Wadjo TV m’a apporté de la visibilité et de nouveaux contacts.', 4),
        ]
        for i, (poste, texte, note) in enumerate(temoignages, start=1):
            TemoignageClient.objects.create(
                nom=f'Client exemple {i}', poste=f'{poste} {MARQUE}', texte=texte, note=note, ordre=i,
            )
        equipe = [
            ('Président-directeur général', 'equipe/membre-1.png'),
            ('Directrice générale adjointe', 'equipe/membre-2.png'),
            ('Directeur des opérations', 'equipe/membre-3.png'),
            ('Directrice marketing et communication', 'equipe/membre-5.jpg'),
        ]
        for i, (poste, photo) in enumerate(equipe, start=1):
            MembreEquipe.objects.create(
                nom=f'Membre exemple {i}', poste=poste, ordre=i, photo=image(photo),
                bio=f'Profil de démonstration {MARQUE}.',
            )
        self.stdout.write('   ✅ 3 témoignages et 4 membres d’équipe')

    def demandes(self):
        MessageContact.objects.create(
            nom='Exemple', prenom='Awa', email='awa@example.com', telephone='+226 70 00 00 00',
            organisation='Association exemple', objet='formation', sujet='Formation',
            message='Bonjour, je souhaite des informations sur vos prochaines sessions.', consentement=True,
        )
        MessageContact.objects.create(
            nom='Exemple', prenom='Ibrahim', email='ibrahim@example.com', objet='partenariat',
            sujet='Partenariat', message='Nous aimerions sponsoriser une émission Wadjo TV.', consentement=True,
            statut='en_cours',
        )
        DemandeDevis.objects.create(
            nom='Exemple', prenom='Fatou', email='fatou@example.com', telephone='+226 70 00 00 01',
            organisation='Entreprise exemple', service='streaming', budget='1m_5m',
            description_projet='Diffusion en direct d’une conférence de deux jours avec 3 caméras.',
            date_souhaitee=timezone.localdate() + timedelta(days=30), lieu='Ouagadougou',
        )
        formation = Formation.objects.filter(slug=PREFIXE + 'realisation-audiovisuelle').first()
        InscriptionFormation.objects.create(
            formation=formation, nom='Exemple', prenom='Moussa', email='moussa@example.com',
            telephone='+226 70 00 00 02', message='Est-il possible de payer en deux fois ?',
        )
        self.stdout.write('   ✅ 2 messages, 1 demande de devis, 1 inscription (pour tester l’admin)')
