from django.db.models import Prefetch
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET

from actualites.models import Article
from poles.models import Pole, ServicePole, VideoWadjoTV
from realisations.models import Realisation

from core.context_processors import get_site_info
from core.models import ChiffreCle, MembreEquipe, Partenaire, SlideHero, TemoignageClient

# Valeurs affichées tant que le champ « valeurs » n'est pas renseigné dans l'admin.
VALEURS_DEFAUT = [
    {'icone': 'bi-star-fill', 'nom': 'Excellence',
     'description': "Nous visons l'excellence dans tout ce que nous faisons."},
    {'icone': 'bi-shield-fill-check', 'nom': 'Intégrité',
     'description': 'Nous agissons avec transparence et éthique.'},
    {'icone': 'bi-lightning-charge-fill', 'nom': 'Innovation',
     'description': 'Nous concevons des solutions modernes et adaptées aux réalités africaines.'},
    {'icone': 'bi-people-fill', 'nom': 'Collaboration',
     'description': 'Nous croyons à la force du travail d’équipe et des partenariats.'},
    {'icone': 'bi-heart-fill', 'nom': 'Impact social',
     'description': 'Nous contribuons au développement des individus et des communautés.'},
]


def _poles_avec_services():
    return Pole.objects.filter(actif=True).prefetch_related(
        Prefetch(
            'services',
            queryset=ServicePole.objects.filter(actif=True).order_by('ordre'),
            to_attr='services_actifs',
        )
    ).order_by('ordre')


def _completer(prioritaires, tous, nombre):
    """Éléments mis en avant d'abord, complétés par les plus récents."""
    selection = list(prioritaires[:nombre])
    if len(selection) < nombre:
        deja = [obj.pk for obj in selection]
        selection += list(tous.exclude(pk__in=deja)[:nombre - len(selection)])
    return selection


def accueil(request):
    """Page d'accueil : tout le contenu provient de l'administration."""
    realisations = Realisation.objects.filter(actif=True).select_related('pole', 'categorie')
    vedettes = _completer(realisations.filter(en_vedette=True), realisations, 6)
    if 3 < len(vedettes) < 6:
        vedettes = vedettes[:3]  # grille de 3 colonnes : pas de carte orpheline

    videos = VideoWadjoTV.objects.filter(actif=True).order_by('-date_publication', 'ordre')
    videos_accueil = _completer(videos.filter(en_vedette=True), videos, 3)

    return render(request, 'core/accueil.html', {
        'slides': SlideHero.objects.filter(actif=True).order_by('ordre'),
        'poles': _poles_avec_services(),
        'chiffres': ChiffreCle.objects.filter(actif=True),
        'realisations': vedettes,
        'videos': videos_accueil,
        'pole_wadjo': Pole.objects.filter(code='wadjotv', actif=True).first(),
        'articles': Article.objects.filter(statut='publie')
                                   .select_related('categorie')
                                   .order_by('-date_publication')[:3],
        'partenaires': Partenaire.objects.filter(actif=True),
        'temoignages': TemoignageClient.objects.filter(actif=True)[:3],
    })


def groupe(request):
    """Présentation du groupe : histoire, valeurs, chiffres, gouvernance."""
    return render(request, 'core/groupe.html', {
        'info': get_site_info(),
        'valeurs_defaut': VALEURS_DEFAUT,
        'poles': _poles_avec_services(),
        'chiffres': ChiffreCle.objects.filter(actif=True),
        'equipe': MembreEquipe.objects.filter(actif=True),
        'partenaires': Partenaire.objects.filter(actif=True),
        'titre_page': 'Le Groupe',
    })


def confidentialite(request):
    return render(request, 'core/confidentialite.html', {
        'titre_page': 'Politique de confidentialité',
    })


@require_GET
def robots_txt(request):
    lignes = [
        'User-agent: *',
        'Disallow: /admin/',
        'Disallow: /ckeditor/',
        'Disallow: /contact/merci/',
        f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}",
    ]
    return HttpResponse('\n'.join(lignes) + '\n', content_type='text/plain')


def page_404(request, exception):
    return render(request, '404.html', status=404)


def page_500(request):
    # Gabarit autonome : il ne doit dépendre d'aucune requête en base.
    return render(request, '500.html', status=500)
