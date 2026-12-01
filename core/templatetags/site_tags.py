import re

from django import template
from django.templatetags.static import static

register = template.Library()

_HEX = re.compile(r'^#(?:[0-9a-fA-F]{3}){1,2}$')
_ICONE = re.compile(r'^bi-[a-z0-9-]+$')

# Illustrations utilisées tant qu'aucune image n'est téléversée pour un pôle.
_ILLUSTRATIONS_POLES = {
    'oloustream': 'regie',
    'lagazelle': 'digital',
    'wadjotv': 'scene',
    'sentrio': 'datacenter',
    'expertia': 'diplomes',
}


@register.filter
def couleur_sure(valeur, defaut='#E3261C'):
    """N'autorise qu'une couleur hexadécimale (utilisée dans des attributs style)."""
    valeur = (valeur or '').strip()
    return valeur if _HEX.match(valeur) else defaut


@register.filter
def icone_sure(valeur, defaut='bi-circle-fill'):
    valeur = (valeur or '').strip()
    return valeur if _ICONE.match(valeur) else defaut


@register.simple_tag
def illustration(nom, largeur=800):
    """Chemin d'une illustration optimisée : {% illustration 'regie' 1600 %}."""
    return static(f'images/optim/{nom}-{largeur}.webp')


@register.simple_tag
def image_pole(pole, largeur=800):
    """Image principale du pôle, ou illustration par défaut selon son code."""
    if getattr(pole, 'image_principale', None):
        return pole.image_principale.url
    nom = _ILLUSTRATIONS_POLES.get(getattr(pole, 'code', ''), 'regie')
    return static(f'images/optim/{nom}-{largeur}.webp')


@register.simple_tag
def banniere_pole(pole, largeur=1600):
    if getattr(pole, 'image_banniere', None):
        return pole.image_banniere.url
    return image_pole(pole, largeur)
