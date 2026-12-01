from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from actualites.models import Article, CategorieArticle
from contact.models import DemandeDevis, MessageContact
from core.models import InformationGroupe
from core.utils import extraire_id_youtube, lien_telephone, url_integration_video
from formations.models import Formation, InscriptionFormation
from poles.models import Pole, VideoWadjoTV
from realisations.models import Realisation

GIF = (
    b'GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04'
    b'\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;'
)


class UtilitairesTests(TestCase):
    def test_extraction_id_youtube(self):
        for url in (
            'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
            'https://youtu.be/dQw4w9WgXcQ?t=10',
            'https://www.youtube.com/embed/dQw4w9WgXcQ',
            'https://www.youtube.com/shorts/dQw4w9WgXcQ',
            'https://m.youtube.com/watch?v=dQw4w9WgXcQ&feature=share',
            'dQw4w9WgXcQ',
        ):
            self.assertEqual(extraire_id_youtube(url), 'dQw4w9WgXcQ', url)
        self.assertIsNone(extraire_id_youtube('https://example.com/watch?v=dQw4w9WgXcQ'))
        self.assertIsNone(extraire_id_youtube(''))

    def test_url_integration(self):
        self.assertIn('youtube-nocookie.com/embed/dQw4w9WgXcQ',
                      url_integration_video('https://youtu.be/dQw4w9WgXcQ'))
        self.assertEqual(url_integration_video('https://vimeo.com/76979871'),
                         'https://player.vimeo.com/video/76979871')
        self.assertIsNone(url_integration_video('https://example.com/video.mp4'))

    def test_lien_telephone(self):
        self.assertEqual(lien_telephone('+226 25 65 53 95'), '+22625655395')
        self.assertEqual(lien_telephone('00226 25 65 53 95'), '+22625655395')


class PagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.pole = Pole.objects.create(
            code='oloustream', nom='OLOUSTREAM', slug='oloustream', sous_titre='Prod',
            signature='Sig', description_courte='Desc', description_longue='<p>Long</p>',
            icone='bi-camera-video-fill',
        )

    def test_pages_publiques(self):
        for nom in ('core:accueil', 'core:groupe', 'core:confidentialite', 'poles:liste',
                    'realisations:liste', 'actualites:liste', 'formations:liste',
                    'wadjo_tv', 'contact:contact', 'contact:devis', 'contact:merci'):
            with self.subTest(page=nom):
                self.assertEqual(self.client.get(reverse(nom)).status_code, 200)

    def test_detail_pole(self):
        reponse = self.client.get(self.pole.get_absolute_url())
        self.assertContains(reponse, 'OLOUSTREAM')

    def test_details_inexistants_renvoient_404(self):
        for url in ('/realisations/inconnue/', '/formations/inconnue/',
                    '/actualites/inconnu/', '/poles/inconnu/'):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 404)

    def test_sitemap_et_robots(self):
        self.assertEqual(self.client.get('/sitemap.xml').status_code, 200)
        self.assertContains(self.client.get('/robots.txt'), 'Sitemap:')

    def test_coordonnees_par_defaut_sans_fiche(self):
        reponse = self.client.get(reverse('core:accueil'))
        self.assertContains(reponse, 'tel:+22625655395')
        self.assertFalse(InformationGroupe.objects.exists())  # aucune écriture sur un GET

    def test_ancien_lien_devis_redirige(self):
        reponse = self.client.get('/contact/?objet=devis&pole=sentrio')
        self.assertRedirects(reponse, '/contact/devis/?pole=sentrio')


class ContenusTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.pole = Pole.objects.create(
            code='wadjotv', nom='WADJO TV', slug='wadjo-tv', sous_titre='Média',
            signature='', description_courte='Desc', description_longue='', icone='bi-tv',
        )

    def test_realisation_detail_et_masquage(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        r = Realisation.objects.create(
            titre='Gala', slug='gala', client='Client', pole=self.pole,
            description_courte='Courte', annee=2025,
            image_principale=SimpleUploadedFile('a.gif', GIF, content_type='image/gif'),
        )
        self.assertContains(self.client.get(r.get_absolute_url()), 'Gala')
        r.actif = False
        r.save()
        self.assertEqual(self.client.get(r.get_absolute_url()).status_code, 404)

    def test_article_compteur_et_brouillon(self):
        cat = CategorieArticle.objects.create(nom='Groupe', slug='groupe')
        a = Article.objects.create(titre='Titre', slug='titre', categorie=cat, resume='R',
                                   contenu='<p>C</p>', statut='publie', image_principale='x.jpg')
        self.client.get(a.get_absolute_url())
        self.client.get(a.get_absolute_url())
        a.refresh_from_db()
        self.assertEqual(a.vues, 2)
        a.statut = 'brouillon'
        a.save()
        self.assertEqual(self.client.get(a.get_absolute_url()).status_code, 404)
        self.assertContains(self.client.get(reverse('actualites:categorie', args=['groupe'])), 'Groupe')

    def test_video_youtube_id_automatique(self):
        v = VideoWadjoTV.objects.create(titre='V', url_video='https://youtu.be/dQw4w9WgXcQ')
        self.assertEqual(v.video_id, 'dQw4w9WgXcQ')
        self.assertIn('i.ytimg.com', v.get_thumbnail_url())
        self.assertContains(self.client.get(reverse('wadjo_tv')), 'data-video-embed')


@override_settings(NOTIFICATION_EMAILS=['equipe@example.com'])
class FormulairesTests(TestCase):
    def setUp(self):
        cache.clear()

    def _contact(self, **extra):
        donnees = {
            'nom': 'Ouédraogo', 'prenom': 'Awa', 'email': 'AWA@example.com',
            'telephone': '+226 70 00 00 00', 'objet': 'digital',
            'message': 'Bonjour, je souhaite un accompagnement.', 'consentement': 'on',
        }
        donnees.update(extra)
        return self.client.post(reverse('contact:contact'), donnees)

    def test_contact_valide(self):
        reponse = self._contact()
        self.assertRedirects(reponse, reverse('contact:merci'), fetch_redirect_response=False)
        m = MessageContact.objects.get()
        self.assertEqual(m.email, 'awa@example.com')
        self.assertEqual(m.sujet, 'Communication digitale')
        self.assertTrue(m.consentement)
        self.assertEqual(m.ip_address, '127.0.0.1')
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].reply_to, ['awa@example.com'])
        self.assertContains(self.client.get(reverse('contact:merci')), 'Message bien envoyé')

    def test_contact_sans_consentement(self):
        reponse = self._contact(consentement='')
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, 'politique de confidentialité')
        self.assertFalse(MessageContact.objects.exists())

    def test_contact_email_et_telephone_invalides(self):
        reponse = self._contact(email='pas-un-email', telephone='abc')
        self.assertContains(reponse, 'aria-invalid="true"')
        self.assertFalse(MessageContact.objects.exists())

    def test_contact_robot_ignore(self):
        reponse = self._contact(site_web='http://spam.example')
        self.assertRedirects(reponse, reverse('contact:merci'))
        self.assertFalse(MessageContact.objects.exists())
        self.assertEqual(len(mail.outbox), 0)

    def test_limitation_des_envois(self):
        for _ in range(5):
            self._contact()
        reponse = self._contact()
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(MessageContact.objects.count(), 5)

    def test_devis(self):
        reponse = self.client.post(reverse('contact:devis'), {
            'nom': 'Sawadogo', 'email': 'x@example.com', 'telephone': '+226 70 00 00 00',
            'service': 'streaming', 'description_projet': 'Diffusion en direct d’une conférence de deux jours.',
            'budget': 'a_definir', 'consentement': 'on',
        })
        self.assertRedirects(reponse, reverse('contact:merci'))
        self.assertEqual(DemandeDevis.objects.get().service, 'streaming')
        self.assertEqual(len(mail.outbox), 1)

    def test_devis_date_passee_refusee(self):
        reponse = self.client.post(reverse('contact:devis'), {
            'nom': 'S', 'email': 'x@example.com', 'telephone': '+226 70 00 00 00',
            'service': 'streaming', 'description_projet': 'Une description suffisamment longue.',
            'budget': 'a_definir', 'date_souhaitee': '2000-01-01', 'consentement': 'on',
        })
        self.assertContains(reponse, 'dans le passé')
        self.assertFalse(DemandeDevis.objects.exists())

    def test_inscription_formation(self):
        f = Formation.objects.create(
            titre='Montage', slug='montage', description_courte='C',
            description_longue='<p>L</p>', duree='3 jours',
        )
        donnees = {'prenom': 'Awa', 'nom': 'Ouédraogo', 'email': 'awa@example.com',
                   'telephone': '+226 70 00 00 00', 'consentement': 'on'}
        reponse = self.client.post(f.get_absolute_url(), donnees)
        self.assertRedirects(reponse, f.get_absolute_url() + '#inscription', fetch_redirect_response=False)
        self.assertEqual(InscriptionFormation.objects.get().formation, f)
        # doublon refusé
        reponse = self.client.post(f.get_absolute_url(), donnees)
        self.assertContains(reponse, 'existe déjà')
        self.assertEqual(InscriptionFormation.objects.count(), 1)

    def test_inscription_fermee_si_complet(self):
        f = Formation.objects.create(
            titre='Complet', slug='complet', description_courte='C',
            description_longue='<p>L</p>', duree='1 jour', statut='complet',
        )
        self.client.post(f.get_absolute_url(), {
            'prenom': 'A', 'nom': 'B', 'email': 'a@example.com',
            'telephone': '+226 70 00 00 00', 'consentement': 'on',
        })
        self.assertFalse(InscriptionFormation.objects.exists())


class DeploiementTests(TestCase):
    def test_partenaires_seulement_ne_modifie_rien_d_autre(self):
        from io import StringIO
        from django.core.management import call_command
        from core.models import Partenaire
        InformationGroupe.objects.create(pk=1, nom='Nom saisi en ligne', description_courte='x',
                                         description_longue='x', adresse='A', telephone='1',
                                         whatsapp='1', email='a@example.com')
        with self.settings(MEDIA_ROOT=self._media()):
            call_command('initialiser_site', '--partenaires-seulement', stdout=StringIO())
        self.assertEqual(InformationGroupe.objects.get().nom, 'Nom saisi en ligne')
        self.assertFalse(Pole.objects.exists())
        self.assertEqual(Partenaire.objects.count(), 14)

    def _media(self):
        import tempfile
        dossier = tempfile.mkdtemp()
        self.addCleanup(__import__('shutil').rmtree, dossier, True)
        return dossier
