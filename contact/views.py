from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings


def contact(request):
    """Page de contact - Design maquette"""

    if request.method == 'POST':
        # Récupération des données du formulaire
        nom = request.POST.get('nom', '').strip()
        email = request.POST.get('email', '').strip()
        telephone = request.POST.get('telephone', '').strip()
        organisation = request.POST.get('organisation', '').strip()
        objet = request.POST.get('objet', '').strip()
        message_texte = request.POST.get('message', '').strip()
        consentement = request.POST.get('consentement') == 'on'

        # Validation
        if not all([nom, email, message_texte]):
            messages.error(request, 'Veuillez remplir tous les champs obligatoires.')
        elif not consentement:
            messages.error(request, 'Veuillez accepter la politique de confidentialité.')
        else:
            # Sauvegarder en base de données
            try:
                from .models import MessageContact
                MessageContact.objects.create(
                    nom=nom,
                    email=email,
                    telephone=telephone,
                    organisation=organisation,
                    objet=objet or 'autre',
                    sujet=objet or 'Contact',
                    message=message_texte,
                    consentement=consentement,
                )
            except Exception as e:
                print(f"Erreur : {e}")

            messages.success(
                request,
                'Votre message a bien été envoyé ! Nous vous répondrons rapidement.'
            )
            return redirect('contact:contact')

    return render(request, 'contact/contact.html')


def contact_merci(request):
    """Page de remerciement (optionnelle)"""
    return render(request, 'contact/contact.html')