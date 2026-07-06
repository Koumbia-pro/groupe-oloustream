from django.shortcuts import render, get_object_or_404


def realisations_liste(request):
    """Page liste des réalisations - Design maquette"""
    return render(request, 'realisations/liste.html')


def realisation_detail(request, slug):
    """Détail d'une réalisation"""
    return render(request, 'realisations/detail.html', {'slug': slug})