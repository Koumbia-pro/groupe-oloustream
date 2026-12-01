from urllib.parse import urlencode

from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache

from core.forms import compter_envoi, limite_atteinte
from core.utils import ip_client, notifier_equipe

from .forms import ContactForm, DevisForm
from .models import DemandeDevis, MessageContact

# Pôle (paramètre ?pole=) -> sujet de contact et prestation de devis présélectionnés
POLE_VERS_OBJET = {
    'oloustream': 'audiovisuel',
    'lagazelle': 'digital',
    'wadjotv': 'wadjo',
    'sentrio': 'securite',
    'expertia': 'formation',
}
POLE_VERS_SERVICE = {
    'lagazelle': 'digital',
    'sentrio': 'securite',
    'expertia': 'formation_audio',
}

MESSAGE_LIMITE = (
    'Vous avez envoyé plusieurs demandes en peu de temps. '
    'Merci de patienter quelques minutes ou de nous appeler directement.'
)


@never_cache
def contact(request):
    """Formulaire de contact général."""
    # Les anciens liens « ?objet=devis » mènent au formulaire de devis dédié.
    if request.method == 'GET' and request.GET.get('objet') == 'devis':
        url = reverse('contact:devis')
        if request.GET.get('pole'):
            url += '?' + urlencode({'pole': request.GET['pole']})
        return redirect(url)

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if limite_atteinte(request, 'contact'):
            messages.error(request, MESSAGE_LIMITE)
        elif form.is_valid():
            compter_envoi(request, 'contact')
            if form.est_spam:
                # On simule un succès pour ne pas renseigner le robot.
                return redirect('contact:merci')
            message_contact = form.save(commit=False)
            message_contact.ip_address = ip_client(request)
            message_contact.save()
            notifier_equipe(
                f'Nouveau message : {message_contact.sujet}',
                _resume_contact(message_contact),
                reply_to=message_contact.email,
            )
            request.session['confirmation'] = 'contact'
            return redirect('contact:merci')
        else:
            messages.error(request, 'Le formulaire contient des erreurs : merci de les corriger.')
    else:
        initial = {}
        objet = request.GET.get('objet') or POLE_VERS_OBJET.get(request.GET.get('pole', ''))
        if objet in dict(MessageContact.OBJET_CHOICES):
            initial['objet'] = objet
        form = ContactForm(initial=initial)

    return render(request, 'contact/contact.html', {
        'form': form,
        'titre_page': 'Contact',
    })


@never_cache
def devis(request):
    """Formulaire de demande de devis (modèle DemandeDevis)."""
    if request.method == 'POST':
        form = DevisForm(request.POST)
        if limite_atteinte(request, 'devis'):
            messages.error(request, MESSAGE_LIMITE)
        elif form.is_valid():
            compter_envoi(request, 'devis')
            if form.est_spam:
                return redirect('contact:merci')
            demande = form.save()
            notifier_equipe(
                f'Demande de devis : {demande.get_service_display()}',
                _resume_devis(demande),
                reply_to=demande.email,
            )
            request.session['confirmation'] = 'devis'
            return redirect('contact:merci')
        else:
            messages.error(request, 'Le formulaire contient des erreurs : merci de les corriger.')
    else:
        initial = {}
        service = request.GET.get('service') or POLE_VERS_SERVICE.get(request.GET.get('pole', ''))
        if service in dict(DemandeDevis.SERVICE_CHOICES):
            initial['service'] = service
        form = DevisForm(initial=initial)

    return render(request, 'contact/devis.html', {
        'form': form,
        'titre_page': 'Demander un devis',
    })


def contact_merci(request):
    """Page de confirmation après l'envoi d'un formulaire."""
    confirmation = request.session.pop('confirmation', None)
    return render(request, 'contact/merci.html', {
        'confirmation': confirmation,
        'titre_page': 'Merci',
    })


def _resume_contact(m):
    return (
        f"Nom : {m.get_nom_complet()}\n"
        f"E-mail : {m.email}\n"
        f"Téléphone : {m.telephone or '—'}\n"
        f"Organisation : {m.organisation or '—'}\n"
        f"Objet : {m.get_objet_display()}\n"
        f"Sujet : {m.sujet}\n\n"
        f"{m.message}\n"
    )


def _resume_devis(d):
    return (
        f"Nom : {d.prenom} {d.nom}\n"
        f"E-mail : {d.email}\n"
        f"Téléphone : {d.telephone}\n"
        f"Organisation : {d.organisation or '—'}\n"
        f"Prestation : {d.get_service_display()}\n"
        f"Date souhaitée : {d.date_souhaitee or '—'}\n"
        f"Lieu : {d.lieu or '—'}\n"
        f"Budget : {d.get_budget_display()}\n\n"
        f"{d.description_projet}\n"
    )
