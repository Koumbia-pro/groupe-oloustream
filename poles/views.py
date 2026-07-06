from django.shortcuts import render, get_object_or_404
from .models import Pole, ServicePole, VideoWadjoTV
from realisations.models import Realisation


def poles_liste(request):
    """Liste de tous les pôles"""
    poles = Pole.objects.filter(actif=True).order_by('ordre')

    context = {
        'poles': poles,
        'titre_page': 'Nos Pôles',
    }
    return render(request, 'poles/liste.html', context)


def pole_detail(request, slug):
    """Détail d'un pôle"""
    pole = get_object_or_404(Pole, slug=slug, actif=True)
    services = pole.services.filter(actif=True).order_by('ordre')
    realisations = Realisation.objects.filter(
        pole=pole, actif=True
    ).order_by('-annee')[:6]

    # Vidéos Wadjo TV si c'est le pôle Wadjo
    videos = None
    if pole.code == 'wadjotv':
        videos = VideoWadjoTV.objects.filter(
            actif=True
        ).order_by('-date_publication')[:8]

    # Autres pôles pour navigation
    autres_poles = Pole.objects.filter(
        actif=True
    ).exclude(id=pole.id).order_by('ordre')

    context = {
        'pole': pole,
        'services': services,
        'realisations': realisations,
        'videos': videos,
        'autres_poles': autres_poles,
        'titre_page': pole.nom,
    }
    return render(request, 'poles/detail.html', context)