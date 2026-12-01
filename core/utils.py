"""Fonctions utilitaires partagées par les applications du site."""

import logging
import re
from urllib.parse import parse_qs, quote, urlparse

from django.conf import settings
from django.core.mail import EmailMessage

logger = logging.getLogger('oloustream')

_YOUTUBE_ID = re.compile(r'^[\w-]{11}$')


def extraire_id_youtube(url):
    """Retourne l'identifiant d'une vidéo YouTube à partir de son URL (ou None)."""
    if not url:
        return None
    url = url.strip()
    if _YOUTUBE_ID.match(url):
        return url
    parsed = urlparse(url)
    host = (parsed.hostname or '').lower().removeprefix('www.').removeprefix('m.')
    candidat = None
    if host == 'youtu.be':
        candidat = parsed.path.lstrip('/').split('/')[0]
    elif host in ('youtube.com', 'youtube-nocookie.com', 'music.youtube.com'):
        if parsed.path == '/watch':
            candidat = parse_qs(parsed.query).get('v', [None])[0]
        else:
            morceaux = [m for m in parsed.path.split('/') if m]
            if len(morceaux) >= 2 and morceaux[0] in ('embed', 'shorts', 'live', 'v'):
                candidat = morceaux[1]
    if candidat and _YOUTUBE_ID.match(candidat):
        return candidat
    return None


def extraire_id_vimeo(url):
    if not url:
        return None
    parsed = urlparse(url.strip())
    host = (parsed.hostname or '').lower().removeprefix('www.')
    if host in ('vimeo.com', 'player.vimeo.com'):
        for morceau in reversed([m for m in parsed.path.split('/') if m]):
            if morceau.isdigit():
                return morceau
    return None


def url_integration_video(url):
    """
    Convertit une URL de vidéo (YouTube, Vimeo, Facebook) en URL intégrable
    dans une iframe. Retourne None si la plateforme n'est pas reconnue.
    """
    if not url:
        return None
    youtube_id = extraire_id_youtube(url)
    if youtube_id:
        return f'https://www.youtube-nocookie.com/embed/{youtube_id}?rel=0'
    vimeo_id = extraire_id_vimeo(url)
    if vimeo_id:
        return f'https://player.vimeo.com/video/{vimeo_id}'
    host = (urlparse(url).hostname or '').lower()
    if host.endswith('facebook.com') or host == 'fb.watch':
        return (
            'https://www.facebook.com/plugins/video.php?show_text=false&href='
            + quote(url, safe='')
        )
    return None


def chiffres_seulement(valeur):
    """'+226 25 65 53 95' -> '22625655395' (format attendu par wa.me)."""
    return re.sub(r'\D', '', valeur or '')


def lien_telephone(valeur):
    """'+226 25 65 53 95' -> '+22625655395' (format attendu par tel:)."""
    valeur = (valeur or '').strip()
    prefixe = '+' if valeur.startswith('+') or valeur.startswith('00') else ''
    chiffres = chiffres_seulement(valeur)
    if valeur.startswith('00'):
        chiffres = chiffres[2:]
    return f'{prefixe}{chiffres}' if chiffres else ''


def ip_client(request):
    """Adresse IP du visiteur (derrière un proxy, la première de X-Forwarded-For)."""
    transmise = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if transmise:
        return transmise.split(',')[0].strip() or None
    return request.META.get('REMOTE_ADDR') or None


def notifier_equipe(sujet, corps, reply_to=None):
    """
    Envoie une notification interne. Un échec d'envoi est journalisé mais
    ne bloque jamais l'enregistrement de la demande du visiteur.
    """
    destinataires = [e for e in getattr(settings, 'NOTIFICATION_EMAILS', []) if e]
    if not destinataires:
        return False
    try:
        message = EmailMessage(
            subject=f'[Site OLOUSTREAM] {sujet}',
            body=corps,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=destinataires,
            reply_to=[reply_to] if reply_to else None,
        )
        message.send(fail_silently=False)
        return True
    except Exception:  # noqa: BLE001 — on journalise toute erreur SMTP
        logger.exception("Échec de l'envoi de la notification « %s »", sujet)
        return False

