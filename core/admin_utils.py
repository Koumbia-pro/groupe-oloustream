from django.utils.html import format_html


def apercu_image(fichier, hauteur=48):
    """Miniature HTML pour les listes de l'administration."""
    if not fichier:
        return '—'
    try:
        url = fichier.url
    except ValueError:
        return '—'
    return format_html(
        '<img src="{}" alt="" style="height:{}px;width:auto;max-width:120px;'
        'object-fit:contain;border-radius:4px;background:#f3f3f3" />',
        url, hauteur,
    )
