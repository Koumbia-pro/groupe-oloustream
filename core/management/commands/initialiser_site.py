from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image

from core.models import ChiffreCle, InformationGroupe, Partenaire, TemoignageClient
from poles.models import Pole, ServicePole
from realisations.models import CategorieRealisation
from actualites.models import CategorieArticle
from formations.models import CategorieFormation


class Command(BaseCommand):
    help = 'Initialise le site avec les données de base du Groupe OLOUSTREAM'

    def add_arguments(self, parser):
        parser.add_argument(
            '--exemples',
            action='store_true',
            help="Ajoute aussi des témoignages d'EXEMPLE (fictifs) — à ne pas utiliser en production.",
        )
        parser.add_argument(
            '--partenaires-seulement',
            action='store_true',
            help='Importe uniquement les logos partenaires, sans modifier le reste '
                 '(à utiliser sur un site en ligne déjà rempli).',
        )

    def handle(self, *args, **options):
        if options['partenaires_seulement']:
            self.importer_partenaires()
            return

        self.stdout.write(self.style.WARNING(
            '\n======================================'
        ))
        self.stdout.write(self.style.WARNING(
            '  INITIALISATION DU SITE'
        ))
        self.stdout.write(self.style.WARNING(
            '  GROUPE OLOUSTREAM'
        ))
        self.stdout.write(self.style.WARNING(
            '======================================\n'
        ))

        self.creer_informations_groupe()
        self.creer_chiffres_cles()
        self.creer_poles()
        self.creer_services_oloustream()
        self.creer_services_lagazelle()
        self.creer_services_wadjotv()
        self.creer_services_sentrio()
        self.creer_services_expertia()
        self.creer_categories_realisations()
        self.creer_categories_articles()
        self.creer_categories_formations()
        self.importer_partenaires()
        if options['exemples']:
            self.creer_temoignages()

        self.stdout.write(self.style.SUCCESS(
            '\n✅ Initialisation terminée avec succès !\n'
        ))
        self.stdout.write(self.style.SUCCESS(
            '➡️  Lancez le serveur : python manage.py runserver'
        ))
        self.stdout.write(self.style.SUCCESS(
            '➡️  Admin : http://127.0.0.1:8000/admin/'
        ))
        self.stdout.write(self.style.SUCCESS(
            '➡️  Site : http://127.0.0.1:8000/\n'
        ))

    # =============================================
    # INFORMATIONS DU GROUPE
    # =============================================
    def creer_informations_groupe(self):
        self.stdout.write('📌 Création des informations du groupe...')

        obj, created = InformationGroupe.objects.update_or_create(
            pk=1,
            defaults={
                'nom': 'Groupe OLOUSTREAM',
                'slogan': 'Créer. Produire. Connecter. Sécuriser. Transmettre.',
                'description_courte': (
                    'Un écosystème africain de solutions audiovisuelles, '
                    'digitales, médiatiques, sécuritaires et de formation '
                    'au service des organisations ambitieuses.'
                ),
                'description_longue': '''
                <p>Le Groupe OLOUSTREAM est un <strong>écosystème africain intégré</strong>
                fondé avec une vision claire : rassembler sous un même toit toutes les
                compétences nécessaires pour accompagner les organisations dans leur
                transformation numérique, leur visibilité et leur montée en compétences.</p>

                <p>À travers ses cinq pôles complémentaires — <strong>OLOUSTREAM</strong>
                (production audiovisuelle), <strong>LA GAZELLE</strong> (communication digitale),
                <strong>WADJO TV</strong> (média digital), <strong>SENTRIO</strong>
                (sécurité intelligente) et <strong>EXPERTIA ACADEMY</strong>
                (formation professionnelle) — le groupe offre une gamme complète
                de services couvrant l'ensemble du cycle de la communication moderne.</p>

                <p>Notre approche intégrée permet à nos clients — institutions publiques,
                ONG, entreprises privées, marques, médias et entrepreneurs — de bénéficier
                d'un interlocuteur unique pour tous leurs besoins, avec la garantie
                d'une cohérence stratégique et d'une exécution de qualité.</p>
                ''',
                'histoire': '''
                <p>Fondé en 2015, le Groupe OLOUSTREAM est né de la conviction que
                l'Afrique dispose de tous les talents nécessaires pour produire des
                contenus de qualité internationale et proposer des solutions innovantes
                dans les domaines de l'audiovisuel, du digital et de la technologie.</p>

                <p>Depuis sa création, le groupe n'a cessé de croître, passant d'une
                simple structure de production audiovisuelle à un véritable écosystème
                intégré comptant cinq pôles d'excellence.</p>
                ''',
                'vision': (
                    'Être l\'écosystème africain de référence dans la production '
                    'audiovisuelle, la diffusion numérique, la communication digitale, '
                    'la sécurité intelligente, la formation professionnelle et les '
                    'médias à impact.'
                ),
                'mission': (
                    'Accompagner les organisations, marques, institutions, entrepreneurs '
                    'et talents africains dans leur transformation numérique, leur '
                    'visibilité et leur montée en compétences, grâce à des solutions '
                    'intégrées, innovantes et accessibles.'
                ),
                # Laissé vide : le site affiche alors la liste de valeurs par défaut.
                'valeurs': '',
                'ambition': (
                    'Rayonner au-delà des frontières et devenir un acteur '
                    'incontournable du développement des industries créatives, '
                    'numériques et sécuritaires en Afrique de l\'Ouest et au-delà.'
                ),
                'adresse': 'Ouagadougou, Burkina Faso',
                'telephone': '+226 25 65 53 95',
                'whatsapp': '+226 25 65 53 95',
                'email': 'contact@groupeoloustream.com',
                'horaires': 'Lundi - Vendredi : 08h00 - 18h00',
                'facebook': 'https://facebook.com/groupeoloustream',
                'youtube': 'https://youtube.com/@groupeoloustream',
                'instagram': 'https://instagram.com/groupeoloustream',
                'linkedin': 'https://linkedin.com/company/groupeoloustream',
                'twitter': 'https://twitter.com/groupeoloustream',
                'meta_description': (
                    'Groupe OLOUSTREAM - Écosystème africain de solutions '
                    'audiovisuelles, digitales, médiatiques, sécuritaires '
                    'et de formation.'
                ),
            }
        )

        status = '✅ Créé' if created else '🔄 Mis à jour'
        self.stdout.write(f'   {status} : Informations du groupe')

    # =============================================
    # CHIFFRES CLES
    # =============================================
    def creer_chiffres_cles(self):
        self.stdout.write('📌 Création des chiffres clés...')

        chiffres = [
            {
                'icone': 'bi-camera-video-fill',
                'nombre': '500+',
                'label': 'Projets réalisés',
                'ordre': 1,
            },
            {
                'icone': 'bi-globe2',
                'nombre': '10+',
                'label': 'Pays couverts',
                'ordre': 2,
            },
            {
                'icone': 'bi-people-fill',
                'nombre': '50K+',
                'label': 'Personnes touchées',
                'ordre': 3,
            },
            {
                'icone': 'bi-hand-thumbs-up-fill',
                'nombre': '80+',
                'label': 'Partenariats',
                'ordre': 4,
            },
            {
                'icone': 'bi-calendar-check-fill',
                'nombre': '8+',
                'label': 'Années d\'expérience',
                'ordre': 5,
            },
            {
                'icone': 'bi-mortarboard-fill',
                'nombre': '300+',
                'label': 'Jeunes formés',
                'ordre': 6,
            },
        ]

        for c in chiffres:
            obj, created = ChiffreCle.objects.update_or_create(
                label=c['label'],
                defaults=c
            )
            status = '✅' if created else '🔄'
            self.stdout.write(f'   {status} Chiffre : {c["label"]}')

    # =============================================
    # POLES
    # =============================================
    def creer_poles(self):
        self.stdout.write('📌 Création des pôles...')

        poles_data = [
            {
                'code': 'oloustream',
                'nom': 'OLOUSTREAM',
                'slug': 'oloustream',
                'sous_titre': 'Production Audiovisuelle & Diffusion Numérique',
                'signature': 'Produire l\'impact. Diffuser sans limite.',
                'description_courte': (
                    'OLOUSTREAM conçoit, produit et diffuse des contenus '
                    'audiovisuels professionnels pour les institutions, '
                    'entreprises, ONG, marques, médias et événements.'
                ),
                'description_longue': '''
                <p><strong>OLOUSTREAM</strong> est le pôle historique du Groupe.
                Spécialisé dans la <strong>production audiovisuelle professionnelle</strong>
                et la <strong>diffusion numérique</strong>, il accompagne les organisations
                dans la création de contenus visuels à fort impact.</p>

                <p>De la captation multicaméras au live streaming professionnel,
                en passant par le studio podcast vidéo, la production documentaire
                et la postproduction, OLOUSTREAM propose une gamme complète
                de services audiovisuels de qualité internationale.</p>

                <p>Notre équipe technique expérimentée et notre équipement
                de pointe nous permettent de couvrir tout type d'événement,
                de conférence, de cérémonie ou de projet audiovisuel,
                partout en Afrique de l'Ouest et au-delà.</p>
                ''',
                'couleur_principale': '#8B0000',
                'couleur_secondaire': '#2C2C2C',
                'icone': 'bi-camera-video-fill',
                'bouton1_texte': 'Découvrir OLOUSTREAM',
                'bouton2_texte': 'Demander un devis audiovisuel',
                'bouton3_texte': 'Voir les réalisations',
                'ordre': 1,
                'actif': True,
                'en_vedette': True,
                'meta_description': (
                    'OLOUSTREAM - Production audiovisuelle professionnelle, '
                    'live streaming, studio podcast et captation multicaméras.'
                ),
            },
            {
                'code': 'lagazelle',
                'nom': 'LA GAZELLE',
                'slug': 'la-gazelle',
                'sous_titre': 'Agence Web Marketing, Communication Digitale & Éditions',
                'signature': 'La Gazelle, l\'Élan Des Marques.',
                'description_courte': (
                    'LA GAZELLE accompagne les marques, entreprises, '
                    'personnalités et institutions dans leur positionnement '
                    'digital, leur visibilité et leur croissance.'
                ),
                'description_longue': '''
                <p><strong>LA GAZELLE</strong> est l'agence de communication
                digitale du Groupe OLOUSTREAM. Elle accompagne les marques,
                entreprises, personnalités, institutions et projets dans
                leur <strong>positionnement digital</strong>, leur
                <strong>visibilité</strong>, leur <strong>réputation</strong>
                et leur <strong>croissance</strong>.</p>

                <p>De la stratégie de contenu au social media management,
                en passant par le branding, la publicité digitale,
                l'e-réputation et le personal branding, LA GAZELLE
                met à votre disposition une équipe créative et stratégique
                dédiée à votre succès en ligne.</p>
                ''',
                'couleur_principale': '#C9A84C',
                'couleur_secondaire': '#2C2C2C',
                'icone': 'bi-megaphone-fill',
                'bouton1_texte': 'Découvrir La Gazelle',
                'bouton2_texte': 'Confier sa communication',
                'bouton3_texte': 'Demander un audit digital',
                'ordre': 2,
                'actif': True,
                'en_vedette': True,
                'meta_description': (
                    'LA GAZELLE - Communication digitale, social media, '
                    'branding et e-réputation pour marques et institutions.'
                ),
            },
            {
                'code': 'wadjotv',
                'nom': 'WADJO TV',
                'slug': 'wadjo-tv',
                'sous_titre': 'Média Digital & WebTV à Impact',
                'signature': 'La vitrine des talents et initiatives africaines.',
                'description_courte': (
                    'WADJO TV est le média vitrine du Groupe OLOUSTREAM. '
                    'Il valorise les initiatives africaines, les entrepreneurs, '
                    'les talents et les innovations locales.'
                ),
                'description_longue': '''
                <p><strong>WADJO TV</strong> est le <strong>média digital</strong>
                du Groupe OLOUSTREAM. Plus qu'une simple WebTV, c'est une
                plateforme de contenus à impact qui valorise les
                <strong>initiatives africaines</strong>, les
                <strong>entrepreneurs</strong>, les <strong>talents</strong>,
                les <strong>femmes</strong>, les <strong>jeunes</strong>
                et les <strong>innovations locales</strong>.</p>

                <p>À travers des émissions web, des interviews, des reportages,
                des capsules inspirantes et des portraits d'entrepreneurs,
                WADJO TV donne une voix et une visibilité à ceux qui
                construisent l'Afrique de demain.</p>

                <p>WADJO TV est également le <strong>produit d'appel stratégique</strong>
                du groupe : il démontre concrètement l'expertise d'OLOUSTREAM
                dans la production audiovisuelle, le live streaming et
                le storytelling.</p>
                ''',
                'couleur_principale': '#E63946',
                'couleur_secondaire': '#1A1A1A',
                'icone': 'bi-play-circle-fill',
                'bouton1_texte': 'Regarder Wadjo TV',
                'bouton2_texte': 'Proposer un invité',
                'bouton3_texte': 'Sponsoriser une émission',
                'ordre': 3,
                'actif': True,
                'en_vedette': True,
                'meta_description': (
                    'WADJO TV - Média digital africain, émissions web, '
                    'interviews et contenus à impact.'
                ),
            },
            {
                'code': 'sentrio',
                'nom': 'SENTRIO',
                'slug': 'sentrio',
                'sous_titre': 'Sécurité & Infrastructures Intelligentes',
                'signature': 'Surveiller. Anticiper. Sécuriser.',
                'description_courte': (
                    'SENTRIO développe des solutions de sécurité intelligente, '
                    'de surveillance et de contrôle d\'accès pour les espaces '
                    'professionnels et événements.'
                ),
                'description_longue': '''
                <p><strong>SENTRIO</strong> est le pôle
                <strong>sécurité intelligente</strong> du Groupe OLOUSTREAM.
                Il développe et déploie des solutions de surveillance,
                de contrôle d'accès, de monitoring et d'infrastructures
                connectées pour les entreprises, institutions,
                événements et sites sensibles.</p>

                <p>Notre approche combine technologie de pointe et
                expertise terrain pour offrir des solutions sur mesure,
                fiables et évolutives, adaptées aux réalités africaines.</p>
                ''',
                'couleur_principale': '#1B4332',
                'couleur_secondaire': '#2C2C2C',
                'icone': 'bi-shield-fill-check',
                'bouton1_texte': 'Découvrir Sentrio',
                'bouton2_texte': 'Demander une étude de sécurité',
                'bouton3_texte': 'Contacter un conseiller',
                'ordre': 4,
                'actif': True,
                'en_vedette': True,
                'meta_description': (
                    'SENTRIO - Sécurité intelligente, vidéosurveillance, '
                    'contrôle d\'accès et infrastructures connectées.'
                ),
            },
            {
                'code': 'expertia',
                'nom': 'EXPERTIA ACADEMY',
                'slug': 'expertia-academy',
                'sous_titre': 'Formation aux Métiers du Digital et de l\'Audiovisuel',
                'signature': 'Former aujourd\'hui. Révéler demain.',
                'description_courte': (
                    'EXPERTIA ACADEMY accompagne les jeunes, professionnels '
                    'et organisations dans l\'acquisition de compétences '
                    'pratiques dans les métiers du digital et de l\'audiovisuel.'
                ),
                'description_longue': '''
                <p><strong>EXPERTIA ACADEMY</strong> est le centre de
                <strong>formation professionnelle</strong> du Groupe OLOUSTREAM.
                Il accompagne les jeunes, les professionnels, les entrepreneurs
                et les organisations dans l'acquisition de compétences pratiques
                dans les métiers du digital, de l'audiovisuel, de la
                communication et de la création de contenus.</p>

                <p>Nos formations sont conçues pour être immédiatement
                applicables, avec une pédagogie orientée vers la pratique
                et l'insertion professionnelle. Chaque programme est animé
                par des professionnels en activité qui partagent leur
                expertise et leur réseau.</p>
                ''',
                'couleur_principale': '#6C3082',
                'couleur_secondaire': '#2C2C2C',
                'icone': 'bi-mortarboard-fill',
                'bouton1_texte': 'Découvrir les formations',
                'bouton2_texte': 'S\'inscrire',
                'bouton3_texte': 'Programme entreprise',
                'ordre': 5,
                'actif': True,
                'en_vedette': True,
                'meta_description': (
                    'EXPERTIA ACADEMY - Formation professionnelle digital, '
                    'audiovisuel et communication pour jeunes et entreprises.'
                ),
            },
        ]

        for p in poles_data:
            obj, created = Pole.objects.update_or_create(
                code=p['code'],
                defaults=p
            )
            status = '✅' if created else '🔄'
            self.stdout.write(f'   {status} Pôle : {p["nom"]}')

    # =============================================
    # SERVICES OLOUSTREAM
    # =============================================
    def creer_services_oloustream(self):
        self.stdout.write('📌 Services OLOUSTREAM...')
        pole = Pole.objects.get(code='oloustream')

        services = [
            ('Captation multicaméras', 'bi-camera2', 'Captation professionnelle multi-angles pour événements et conférences.', 1),
            ('Live streaming professionnel', 'bi-broadcast', 'Diffusion en direct sur toutes les plateformes avec qualité broadcast.', 2),
            ('Studio podcast vidéo', 'bi-mic-fill', 'Studio équipé pour la production de podcasts vidéo professionnels.', 3),
            ('Production documentaire', 'bi-film', 'Conception et réalisation de documentaires corporate et institutionnels.', 4),
            ('Reportage & couverture événementielle', 'bi-camera-fill', 'Couverture complète de vos événements avec équipe dédiée.', 5),
            ('Postproduction', 'bi-sliders', 'Montage vidéo, étalonnage, effets spéciaux et finalisation professionnelle.', 6),
            ('Régie vidéo', 'bi-display', 'Régie technique complète pour événements live et conférences.', 7),
            ('Location écrans LED', 'bi-tv-fill', 'Mise à disposition d\'écrans LED grand format pour événements.', 8),
            ('Visioconférence professionnelle', 'bi-webcam-fill', 'Solutions de visioconférence haute qualité pour réunions et webinaires.', 9),
            ('Photo corporate et événementielle', 'bi-image-fill', 'Photographie professionnelle pour entreprises et événements.', 10),
        ]

        for nom, icone, desc, ordre in services:
            obj, created = ServicePole.objects.update_or_create(
                pole=pole,
                nom=nom,
                defaults={
                    'icone': icone,
                    'description': desc,
                    'ordre': ordre,
                    'actif': True,
                }
            )
        self.stdout.write(f'   ✅ {len(services)} services créés')

    # =============================================
    # SERVICES LA GAZELLE
    # =============================================
    def creer_services_lagazelle(self):
        self.stdout.write('📌 Services LA GAZELLE...')
        pole = Pole.objects.get(code='lagazelle')

        services = [
            ('Communication digitale', 'bi-chat-dots-fill', 'Stratégie et exécution de votre communication en ligne.', 1),
            ('Social Media Management', 'bi-phone-fill', 'Gestion complète de vos réseaux sociaux.', 2),
            ('Stratégie de contenu', 'bi-pencil-square', 'Conception de stratégies éditoriales performantes.', 3),
            ('Branding', 'bi-palette-fill', 'Création et refonte d\'identité visuelle de marque.', 4),
            ('E-réputation', 'bi-star-fill', 'Surveillance et gestion de votre réputation en ligne.', 5),
            ('Publicité digitale', 'bi-megaphone-fill', 'Campagnes publicitaires ciblées sur les plateformes digitales.', 6),
            ('Conseil en communication', 'bi-lightbulb-fill', 'Accompagnement stratégique en communication.', 7),
            ('Personal branding', 'bi-person-badge-fill', 'Construction de votre marque personnelle en ligne.', 8),
            ('Édition et contenus éditoriaux', 'bi-journal-text', 'Création de contenus éditoriaux et publications.', 9),
        ]

        for nom, icone, desc, ordre in services:
            obj, created = ServicePole.objects.update_or_create(
                pole=pole, nom=nom,
                defaults={'icone': icone, 'description': desc, 'ordre': ordre, 'actif': True}
            )
        self.stdout.write(f'   ✅ {len(services)} services créés')

    # =============================================
    # SERVICES WADJO TV
    # =============================================
    def creer_services_wadjotv(self):
        self.stdout.write('📌 Services WADJO TV...')
        pole = Pole.objects.get(code='wadjotv')

        services = [
            ('Émissions web', 'bi-play-btn-fill', 'Programmes réguliers sur des thématiques variées.', 1),
            ('Interviews', 'bi-mic-fill', 'Entretiens approfondis avec des personnalités inspirantes.', 2),
            ('Reportages', 'bi-camera-video-fill', 'Reportages terrain sur les initiatives africaines.', 3),
            ('Capsules inspirantes', 'bi-lightning-fill', 'Courtes vidéos motivantes et inspirantes.', 4),
            ('Portraits d\'entrepreneurs', 'bi-person-workspace', 'Mise en lumière de parcours entrepreneuriaux.', 5),
            ('Contenus jeunesse et femmes', 'bi-people-fill', 'Programmes dédiés aux jeunes et aux femmes.', 6),
            ('Programmes spéciaux', 'bi-star-fill', 'Éditions spéciales et événements médiatiques.', 7),
            ('Lives et rediffusions', 'bi-broadcast-pin', 'Émissions en direct et replay disponibles.', 8),
        ]

        for nom, icone, desc, ordre in services:
            obj, created = ServicePole.objects.update_or_create(
                pole=pole, nom=nom,
                defaults={'icone': icone, 'description': desc, 'ordre': ordre, 'actif': True}
            )
        self.stdout.write(f'   ✅ {len(services)} services créés')

    # =============================================
    # SERVICES SENTRIO
    # =============================================
    def creer_services_sentrio(self):
        self.stdout.write('📌 Services SENTRIO...')
        pole = Pole.objects.get(code='sentrio')

        services = [
            ('Vidéosurveillance intelligente', 'bi-eye-fill', 'Systèmes de vidéosurveillance avec analyse intelligente.', 1),
            ('Contrôle d\'accès', 'bi-door-closed-fill', 'Solutions de contrôle d\'accès biométrique et badge.', 2),
            ('Monitoring', 'bi-activity', 'Supervision et monitoring en temps réel de vos installations.', 3),
            ('Solutions connectées', 'bi-wifi', 'Infrastructure IoT et solutions connectées.', 4),
            ('Sécurisation d\'espaces', 'bi-shield-lock-fill', 'Audit et sécurisation de vos locaux et espaces.', 5),
            ('Infrastructures intelligentes', 'bi-building-fill-gear', 'Conception d\'infrastructures technologiques intelligentes.', 6),
            ('Supervision événementielle', 'bi-calendar-event-fill', 'Sécurisation et supervision technique d\'événements.', 7),
        ]

        for nom, icone, desc, ordre in services:
            obj, created = ServicePole.objects.update_or_create(
                pole=pole, nom=nom,
                defaults={'icone': icone, 'description': desc, 'ordre': ordre, 'actif': True}
            )
        self.stdout.write(f'   ✅ {len(services)} services créés')

    # =============================================
    # SERVICES EXPERTIA ACADEMY
    # =============================================
    def creer_services_expertia(self):
        self.stdout.write('📌 Services EXPERTIA ACADEMY...')
        pole = Pole.objects.get(code='expertia')

        services = [
            ('Formations certifiantes', 'bi-award-fill', 'Programmes certifiants reconnus par les professionnels.', 1),
            ('Ateliers professionnels', 'bi-tools', 'Sessions pratiques intensives sur des compétences ciblées.', 2),
            ('Coaching carrière', 'bi-compass-fill', 'Accompagnement personnalisé pour votre évolution professionnelle.', 3),
            ('Accompagnement à la reconversion', 'bi-arrow-repeat', 'Programmes adaptés pour changer de métier.', 4),
            ('Formations en audiovisuel', 'bi-camera-video-fill', 'Maîtrisez les techniques de production audiovisuelle.', 5),
            ('Formations en communication digitale', 'bi-phone-fill', 'Devenez expert en communication digitale.', 6),
            ('Formations en création de contenus', 'bi-pencil-square', 'Apprenez à créer des contenus professionnels.', 7),
            ('Programmes pour jeunes talents', 'bi-rocket-takeoff-fill', 'Programmes spéciaux pour les jeunes créatifs.', 8),
        ]

        for nom, icone, desc, ordre in services:
            obj, created = ServicePole.objects.update_or_create(
                pole=pole, nom=nom,
                defaults={'icone': icone, 'description': desc, 'ordre': ordre, 'actif': True}
            )
        self.stdout.write(f'   ✅ {len(services)} services créés')

    # =============================================
    # CATEGORIES REALISATIONS
    # =============================================
    def creer_categories_realisations(self):
        self.stdout.write('📌 Catégories de réalisations...')

        categories = [
            ('Audiovisuel & Live Streaming', 'audiovisuel-live', 'bi-camera-video-fill', 1),
            ('Événementiel', 'evenementiel', 'bi-calendar-event-fill', 2),
            ('Communication Digitale', 'communication-digitale', 'bi-megaphone-fill', 3),
            ('Production Documentaire', 'documentaire', 'bi-film', 4),
            ('Formation', 'formation', 'bi-mortarboard-fill', 5),
            ('Sécurité & Installation', 'securite-installation', 'bi-shield-fill-check', 6),
            ('Média & WebTV', 'media-webtv', 'bi-play-circle-fill', 7),
        ]

        for nom, slug, icone, ordre in categories:
            obj, created = CategorieRealisation.objects.update_or_create(
                slug=slug,
                defaults={'nom': nom, 'icone': icone, 'ordre': ordre}
            )
        self.stdout.write(f'   ✅ {len(categories)} catégories créées')

    # =============================================
    # CATEGORIES ARTICLES
    # =============================================
    def creer_categories_articles(self):
        self.stdout.write('📌 Catégories d\'articles...')

        categories = [
            ('Actualités du groupe', 'actualites-groupe', '#8B0000', 'bi-newspaper', 1),
            ('Communication digitale', 'communication-digitale', '#C9A84C', 'bi-megaphone-fill', 2),
            ('Live streaming & Audiovisuel', 'live-streaming-audiovisuel', '#E63946', 'bi-broadcast', 3),
            ('Sécurité intelligente', 'securite-intelligente', '#1B4332', 'bi-shield-fill-check', 4),
            ('Formation & Métiers d\'avenir', 'formation-metiers', '#6C3082', 'bi-mortarboard-fill', 5),
            ('Wadjo TV', 'wadjo-tv', '#E63946', 'bi-play-circle-fill', 6),
            ('Innovation africaine', 'innovation-africaine', '#0A66C2', 'bi-lightbulb-fill', 7),
        ]

        for nom, slug, couleur, icone, ordre in categories:
            obj, created = CategorieArticle.objects.update_or_create(
                slug=slug,
                defaults={
                    'nom': nom, 'couleur': couleur,
                    'icone': icone, 'ordre': ordre,
                }
            )
        self.stdout.write(f'   ✅ {len(categories)} catégories créées')

    # =============================================
    # CATEGORIES FORMATIONS
    # =============================================
    def creer_categories_formations(self):
        self.stdout.write('📌 Catégories de formations...')

        categories = [
            ('Audiovisuel & Production', 'audiovisuel-production', 'bi-camera-video-fill', 1),
            ('Communication Digitale', 'communication-digitale', 'bi-megaphone-fill', 2),
            ('Création de Contenus', 'creation-contenus', 'bi-pencil-square', 3),
            ('Développement Web', 'developpement-web', 'bi-code-slash', 4),
            ('Entrepreneuriat Digital', 'entrepreneuriat-digital', 'bi-rocket-takeoff-fill', 5),
        ]

        for nom, slug, icone, ordre in categories:
            obj, created = CategorieFormation.objects.update_or_create(
                slug=slug,
                defaults={'nom': nom, 'icone': icone, 'ordre': ordre}
            )
        self.stdout.write(f'   ✅ {len(categories)} catégories créées')

    # =============================================
    # PARTENAIRES (logos fournis dans static/images)
    # =============================================
    PARTENAIRES = [
        ('Suzuki by CFAO', 'partenaires/1.jpg'),
        ('Orange', 'partenaires/2.png'),
        ('AGRA', 'partenaires/3.jpeg'),
        ('BCEAO', 'partenaires/4.png'),
        ('ARCEP', 'partenaires/5.jpeg'),
        ('Focus DigiCom', 'partenaires/6.jpg'),
        ("Université de l'Unité Africaine", 'partenaires/7.jpg'),
        ('BF1', 'partenaires-groupe/1.jpg'),
        ("J'lo Design", 'partenaires-groupe/2.png'),
        ('CFC — Conférencier-Formateur-Coach à succès', 'partenaires-groupe/3.png'),
        ('Banque mondiale', 'partenaires-groupe/4.jpeg'),
        ('BBDA — Bureau Burkinabè du Droit d\'Auteur', 'partenaires-groupe/5.jpg'),
        ('BCI — Building Capacity Institute', 'partenaires-groupe/6.png'),
        ('PNUD (UNDP)', 'partenaires-groupe/7.jpeg'),
    ]

    @staticmethod
    def _logo_optimise(source):
        """Logo converti en PNG RVB(A), 480 px maximum, pour un affichage léger."""
        with Image.open(source) as image:
            mode = 'RGBA' if 'A' in image.getbands() or image.mode == 'P' else 'RGB'
            image = image.convert(mode)
            image.thumbnail((480, 480), Image.LANCZOS)
            tampon = BytesIO()
            image.save(tampon, format='PNG', optimize=True)
        return ContentFile(tampon.getvalue())

    def importer_partenaires(self):
        self.stdout.write('📌 Logos partenaires...')
        dossier = Path(settings.BASE_DIR) / 'static' / 'images'
        crees = 0
        for ordre, (nom, chemin) in enumerate(self.PARTENAIRES, start=1):
            if Partenaire.objects.filter(nom=nom).exists():
                continue
            source = dossier / chemin
            if not source.exists():
                self.stdout.write(self.style.WARNING(f'   ⚠ Fichier manquant : {chemin}'))
                continue
            partenaire = Partenaire(nom=nom, ordre=ordre, actif=True)
            partenaire.logo.save(
                f'{ordre:02d}-{source.stem}.png', self._logo_optimise(source), save=False
            )
            partenaire.save()
            crees += 1
        self.stdout.write(f'   ✅ {crees} partenaire(s) ajouté(s)')

    # =============================================
    # TEMOIGNAGES (EXEMPLES FICTIFS — option --exemples)
    # =============================================
    def creer_temoignages(self):
        self.stdout.write('📌 Création des témoignages...')

        temoignages = [
            {
                'nom': 'Amadou K.',
                'poste': 'Directeur Général - Entreprise ABC',
                'texte': 'Le Groupe OLOUSTREAM a assuré la couverture complète de notre conférence internationale avec un professionnalisme remarquable. Le live streaming était impeccable.',
                'note': 5, 'ordre': 1,
            },
            {
                'nom': 'Marie-Claire D.',
                'poste': 'Responsable Communication - ONG Solidarité',
                'texte': 'LA GAZELLE a transformé notre présence digitale. En 6 mois, nous avons doublé notre audience et renforcé notre crédibilité en ligne.',
                'note': 5, 'ordre': 2,
            },
            {
                'nom': 'Ibrahim S.',
                'poste': 'Entrepreneur - Tech Startup',
                'texte': 'Mon passage sur WADJO TV a été un tournant pour mon entreprise. L\'interview a généré de nombreux contacts et partenariats.',
                'note': 5, 'ordre': 3,
            },
            {
                'nom': 'Fatou B.',
                'poste': 'Chargée de Formation - Ministère',
                'texte': 'EXPERTIA ACADEMY forme nos agents avec une pédagogie pratique et adaptée. Les résultats sont visibles dès le retour en poste.',
                'note': 4, 'ordre': 4,
            },
        ]

        for t in temoignages:
            obj, created = TemoignageClient.objects.update_or_create(
                nom=t['nom'],
                defaults=t
            )
        self.stdout.write(f'   ✅ {len(temoignages)} témoignages créés')