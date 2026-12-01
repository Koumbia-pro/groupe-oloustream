from django.core.paginator import Paginator
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, render

from realisations.models import Realisation

from .models import Pole, ServicePole, VideoWadjoTV


def _services_actifs():
    return Prefetch(
        'services',
        queryset=ServicePole.objects.filter(actif=True).order_by('ordre'),
        to_attr='services_actifs',
    )


def poles_liste(request):
    """Liste de tous les pôles avec leurs services."""
    poles = (
        Pole.objects.filter(actif=True)
        .prefetch_related(_services_actifs())
        .annotate(nb_realisations=Count('realisations', filter=Q(realisations__actif=True)))
        .order_by('ordre')
    )
    return render(request, 'poles/liste.html', {
        'poles': poles,
        'titre_page': 'Nos pôles',
    })


def pole_detail(request, slug):
    """Présentation détaillée d'un pôle."""
    pole = get_object_or_404(Pole, slug=slug, actif=True)
    services = pole.services.filter(actif=True).order_by('ordre')
    realisations = (
        Realisation.objects.filter(pole=pole, actif=True)
        .select_related('categorie')
        .order_by('-annee', '-created_at')[:6]
    )

    videos = None
    if pole.code == 'wadjotv':
        videos = VideoWadjoTV.objects.filter(actif=True).order_by('-date_publication', 'ordre')[:6]

    autres_poles = Pole.objects.filter(actif=True).exclude(pk=pole.pk).order_by('ordre')

    return render(request, 'poles/detail.html', {
        'pole': pole,
        'services': services,
        'realisations': realisations,
        'videos': videos,
        'autres_poles': autres_poles,
        'titre_page': pole.nom,
    })


def wadjo_tv(request):
    """Page média WADJO TV : vidéos publiées, filtrables par catégorie."""
    pole = Pole.objects.filter(code='wadjotv', actif=True).first()
    videos = VideoWadjoTV.objects.filter(actif=True).order_by('-date_publication', 'ordre')

    # order_by() vide : sinon le tri par date fausse le regroupement.
    compte = {
        ligne['categorie']: ligne['nb']
        for ligne in videos.order_by().values('categorie').annotate(nb=Count('id'))
    }
    categories = [
        (code, nom, compte[code])
        for code, nom in VideoWadjoTV.CATEGORIE_CHOICES if compte.get(code)
    ]

    categorie_filtre = request.GET.get('categorie', '')
    if categorie_filtre in dict(VideoWadjoTV.CATEGORIE_CHOICES):
        videos = videos.filter(categorie=categorie_filtre)
    else:
        categorie_filtre = ''

    video_vedette = None
    if not categorie_filtre and not request.GET.get('page'):
        video_vedette = videos.filter(en_vedette=True).first() or videos.first()
        if video_vedette:
            videos = videos.exclude(pk=video_vedette.pk)

    page_obj = Paginator(videos, 12).get_page(request.GET.get('page'))
    services = pole.services.filter(actif=True).order_by('ordre') if pole else []

    return render(request, 'wadjo/wadjo_tv.html', {
        'pole': pole,
        'services': services,
        'video_vedette': video_vedette,
        'page_obj': page_obj,
        'categories': categories,
        'categorie_filtre': categorie_filtre,
        'titre_page': 'WADJO TV',
    })
