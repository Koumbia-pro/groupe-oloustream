from django.shortcuts import render, get_object_or_404


def formations_liste(request):
    """Page liste des formations - Design maquette Expertia Academy"""
    return render(request, 'formations/liste.html')


def formation_detail(request, slug):
    """Détail d'une formation"""
    return render(request, 'formations/detail.html', {'slug': slug})