from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from core.models import TemoignageClient
from poles.models import Pole

from .models import CategorieRealisation, Realisation


def realisations_liste(request):
    """Portfolio : réalisations publiées, filtrables par catégorie et par pôle."""
    realisations = (
        Realisation.objects.filter(actif=True)
        .select_related('pole', 'categorie')
        .order_by('-annee', '-created_at')
    )

    categories = (
        CategorieRealisation.objects
        .annotate(nb=Count('realisations', filter=Q(realisations__actif=True)))
        .filter(nb__gt=0)
        .order_by('ordre')
    )
    poles = Pole.objects.filter(actif=True, realisations__actif=True).distinct().order_by('ordre')

    categorie_filtre = request.GET.get('categorie', '')
    pole_filtre = request.GET.get('pole', '')
    if categorie_filtre:
        realisations = realisations.filter(categorie__slug=categorie_filtre)
    if pole_filtre:
        realisations = realisations.filter(pole__code=pole_filtre)

    page_obj = Paginator(realisations, 9).get_page(request.GET.get('page'))

    return render(request, 'realisations/liste.html', {
        'page_obj': page_obj,
        'categories': categories,
        'poles': poles,
        'categorie_filtre': categorie_filtre,
        'pole_filtre': pole_filtre,
        'temoignages': TemoignageClient.objects.filter(actif=True)[:4],
        'titre_page': 'Réalisations',
    })


def realisation_detail(request, slug):
    """Fiche détaillée d'une réalisation."""
    realisation = get_object_or_404(
        Realisation.objects.select_related('pole', 'categorie'),
        slug=slug, actif=True,
    )
    galerie = realisation.galerie.all().order_by('ordre')

    similaires = Realisation.objects.filter(actif=True).exclude(pk=realisation.pk)
    if realisation.categorie_id:
        similaires = similaires.filter(categorie_id=realisation.categorie_id)
    elif realisation.pole_id:
        similaires = similaires.filter(pole_id=realisation.pole_id)

    return render(request, 'realisations/detail.html', {
        'realisation': realisation,
        'galerie': galerie,
        'similaires': similaires.select_related('pole', 'categorie')[:3],
        'titre_page': realisation.titre,
    })
