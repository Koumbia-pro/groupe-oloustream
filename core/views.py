from django.shortcuts import render
from poles.models import Pole, VideoWadjoTV
from realisations.models import Realisation
from actualites.models import Article
from core.models import (
    ChiffreCle, Partenaire, SlideHero,
    TemoignageClient, InformationGroupe
)


def accueil(request):
    """Page d'accueil - Design maquette"""
    return render(request, 'core/accueil.html')


def groupe(request):
    info = InformationGroupe.get_instance()

    valeurs_defaut = [
        {'icone': 'bi-star-fill', 'nom': 'Excellence'},
        {'icone': 'bi-shield-fill-check', 'nom': 'Intégrité'},
        {'icone': 'bi-lightning-fill', 'nom': 'Innovation'},
        {'icone': 'bi-people-fill', 'nom': 'Collaboration'},
        {'icone': 'bi-trophy-fill', 'nom': 'Performance'},
        {'icone': 'bi-heart-fill', 'nom': 'Impact'},
    ]

    context = {
        'info': info,
        'valeurs_defaut': valeurs_defaut,
        'titre_page': 'Le Groupe',
    }
    return render(request, 'core/groupe.html', context)


def page_404(request, exception):
    return render(request, '404.html', status=404)


def page_500(request):
    return render(request, '500.html', status=500)