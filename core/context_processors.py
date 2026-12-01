from django.conf import settings
from django.db import DatabaseError
from django.utils.functional import SimpleLazyObject


def get_site_info():
    """
    Fiche « Informations Groupe » enregistrée dans l'admin, ou une fiche
    non enregistrée contenant les coordonnées par défaut.
    """
    from core.models import COORDONNEES_PAR_DEFAUT, InformationGroupe

    try:
        info = InformationGroupe.objects.filter(pk=1).first()
    except DatabaseError:  # base pas encore migrée
        info = None
    return info or InformationGroupe(**COORDONNEES_PAR_DEFAUT)


def _poles_navigation():
    from poles.models import Pole

    try:
        return list(
            Pole.objects.filter(actif=True)
            .only('nom', 'slug', 'code', 'icone', 'sous_titre', 'couleur_principale')
            .order_by('ordre')
        )
    except DatabaseError:
        return []


def site_context(request):
    """Données globales disponibles dans tous les gabarits."""
    return {
        'site': SimpleLazyObject(get_site_info),
        'nav_poles': SimpleLazyObject(_poles_navigation),
        'SITE_URL': settings.SITE_URL,
    }
