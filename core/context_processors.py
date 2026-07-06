from django.conf import settings


from django.conf import settings


def site_context(request):
    """
    Context processor pour les informations globales du site.
    Essaie de charger depuis la BDD, sinon valeurs par défaut.
    """

    # Essayer de charger depuis la BDD
    try:
        from core.models import InformationGroupe
        info = InformationGroupe.objects.filter(pk=1).first()

        if info:
            return {
                'SITE_NAME': info.nom,
                'SITE_SLOGAN': info.slogan,
                'SITE_EMAIL': info.email,
                'SITE_PHONE': info.telephone,
                'SITE_WHATSAPP': info.whatsapp,
                'SITE_ADDRESS': info.adresse,
                'SOCIAL_FACEBOOK': info.facebook,
                'SOCIAL_YOUTUBE': info.youtube,
                'SOCIAL_LINKEDIN': info.linkedin,
                'SOCIAL_INSTAGRAM': info.instagram,
                'SOCIAL_TWITTER': info.twitter,
                'SOCIAL_TIKTOK': info.tiktok,
                'INFO_GROUPE': info,
            }
    except Exception:
        pass

    # Valeurs par défaut si BDD pas disponible
    return {
        'SITE_NAME': 'Groupe OLOUSTREAM',
        'SITE_SLOGAN': 'Créer. Produire. Connecter. Sécuriser. Transmettre.',
        'SITE_EMAIL': 'contact@groupeoloustream.com',
        'SITE_PHONE': '+226 25 65 53 95',
        'SITE_WHATSAPP': '+226 25 65 53 95',
        'SITE_ADDRESS': 'Ouagadougou, Burkina-Faso',
        'SOCIAL_FACEBOOK': 'https://facebook.com/groupeoloustream',
        'SOCIAL_YOUTUBE': 'https://youtube.com/@groupeoloustream',
        'SOCIAL_LINKEDIN': 'https://linkedin.com/company/groupeoloustream',
        'SOCIAL_INSTAGRAM': 'https://instagram.com/groupeoloustream',
        'SOCIAL_TWITTER': 'https://twitter.com/groupeoloustream',
        'SOCIAL_TIKTOK': '',
        'INFO_GROUPE': None,
    }

