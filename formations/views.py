from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache

from core.forms import compter_envoi, limite_atteinte
from core.utils import notifier_equipe
from poles.models import Pole

from .forms import InscriptionForm
from .models import CategorieFormation, Formation

STATUTS_VISIBLES = ('disponible', 'complet', 'bientot')


def formations_liste(request):
    """Catalogue des formations d'EXPERTIA ACADEMY, avec filtres et recherche."""
    formations = (
        Formation.objects.filter(statut__in=STATUTS_VISIBLES)
        .select_related('categorie')
        .order_by('ordre', '-created_at')
    )

    categories = (
        CategorieFormation.objects
        .annotate(nb=Count('formations', filter=Q(formations__statut__in=STATUTS_VISIBLES)))
        .filter(nb__gt=0)
        .order_by('ordre')
    )

    filtres = {
        'categorie': request.GET.get('categorie', ''),
        'format': request.GET.get('format', ''),
        'niveau': request.GET.get('niveau', ''),
        'q': request.GET.get('q', '').strip(),
    }
    if filtres['categorie']:
        formations = formations.filter(categorie__slug=filtres['categorie'])
    if filtres['format'] in dict(Formation.FORMAT_CHOICES):
        formations = formations.filter(format_formation=filtres['format'])
    if filtres['niveau'] in dict(Formation.NIVEAU_CHOICES):
        formations = formations.filter(niveau=filtres['niveau'])
    if filtres['q']:
        formations = formations.filter(
            Q(titre__icontains=filtres['q']) | Q(description_courte__icontains=filtres['q'])
        )

    filtre_actif = any(filtres.values())
    vedettes = []
    if not filtre_actif:
        vedettes = list(
            Formation.objects.filter(statut='disponible', en_vedette=True)
            .select_related('categorie')[:3]
        )

    page_obj = Paginator(formations, 9).get_page(request.GET.get('page'))

    return render(request, 'formations/liste.html', {
        'page_obj': page_obj,
        'categories': categories,
        'vedettes': vedettes,
        'filtres': filtres,
        'filtre_actif': filtre_actif,
        'formats': Formation.FORMAT_CHOICES,
        'niveaux': Formation.NIVEAU_CHOICES,
        'pole': Pole.objects.filter(code='expertia', actif=True).first(),
        'titre_page': 'Formations',
    })


@never_cache
def formation_detail(request, slug):
    """Fiche d'une formation et formulaire d'inscription."""
    formation = get_object_or_404(
        Formation.objects.select_related('categorie'),
        slug=slug, statut__in=STATUTS_VISIBLES,
    )
    inscriptions_ouvertes = formation.statut == 'disponible'

    if request.method == 'POST' and inscriptions_ouvertes:
        form = InscriptionForm(request.POST, formation=formation)
        if limite_atteinte(request, 'inscription'):
            messages.error(
                request,
                'Plusieurs demandes ont été envoyées en peu de temps. '
                'Merci de patienter quelques minutes.',
            )
        elif form.is_valid():
            compter_envoi(request, 'inscription')
            if not form.est_spam:
                inscription = form.save()
                notifier_equipe(
                    f'Inscription : {formation.titre}',
                    (
                        f"Formation : {formation.titre}\n"
                        f"Participant : {inscription.prenom} {inscription.nom}\n"
                        f"E-mail : {inscription.email}\n"
                        f"Téléphone : {inscription.telephone}\n"
                        f"Organisation : {inscription.organisation or '—'}\n\n"
                        f"{inscription.message}\n"
                    ),
                    reply_to=inscription.email,
                )
            messages.success(
                request,
                'Votre demande d’inscription est bien enregistrée. '
                'Notre équipe vous contactera pour confirmer votre place.',
            )
            return redirect(f'{formation.get_absolute_url()}#inscription')
        else:
            messages.error(request, 'Le formulaire contient des erreurs : merci de les corriger.')
    else:
        form = InscriptionForm(formation=formation)

    autres = (
        Formation.objects.filter(statut__in=STATUTS_VISIBLES)
        .exclude(pk=formation.pk)
        .select_related('categorie')
    )
    # Même catégorie en priorité, complétée par les autres formations.
    autres_formations = list(autres.filter(categorie_id=formation.categorie_id)[:3]) \
        if formation.categorie_id else []
    if len(autres_formations) < 3:
        deja = [f.pk for f in autres_formations]
        autres_formations += list(autres.exclude(pk__in=deja)[:3 - len(autres_formations)])

    return render(request, 'formations/detail.html', {
        'formation': formation,
        'form': form,
        'inscriptions_ouvertes': inscriptions_ouvertes,
        'autres_formations': autres_formations,
        'titre_page': formation.titre,
    })
