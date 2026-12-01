"""Briques communes aux formulaires publics (contact, devis, inscription)."""

import re

from django import forms
from django.core.cache import cache

from core.utils import ip_client

_TELEPHONE = re.compile(r'^[+()\d][\d\s().-]{5,24}$')

LIMITE_ENVOIS = 5          # envois autorisés par adresse IP…
FENETRE_SECONDES = 600     # …sur une fenêtre de 10 minutes


def limite_atteinte(request, portee):
    """Vrai si l'adresse IP du visiteur a dépassé le quota d'envois."""
    cle = f'envois:{portee}:{ip_client(request) or "inconnue"}'
    return cache.get(cle, 0) >= LIMITE_ENVOIS


def compter_envoi(request, portee):
    cle = f'envois:{portee}:{ip_client(request) or "inconnue"}'
    if not cache.add(cle, 1, FENETRE_SECONDES):
        try:
            cache.incr(cle)
        except ValueError:
            cache.set(cle, 1, FENETRE_SECONDES)


class FormulairePublic(forms.ModelForm):
    """
    ModelForm de base pour les formulaires ouverts au public :
    - champ piège invisible (« site_web ») qui écarte les robots ;
    - consentement obligatoire au traitement des données ;
    - attributs HTML homogènes pour le design.
    """

    site_web = forms.CharField(
        required=False,
        label='Ne pas remplir ce champ',
        widget=forms.TextInput(attrs={'autocomplete': 'off', 'tabindex': '-1'}),
    )
    consentement = forms.BooleanField(
        required=True,
        label="J'accepte que mes données soient utilisées pour traiter ma demande.",
        error_messages={
            'required': 'Merci d’accepter la politique de confidentialité pour continuer.'
        },
    )

    autocomplete = {
        'nom': 'family-name',
        'prenom': 'given-name',
        'email': 'email',
        'telephone': 'tel',
        'organisation': 'organization',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nom, champ in self.fields.items():
            widget = champ.widget
            if isinstance(widget, (forms.CheckboxInput,)):
                widget.attrs.setdefault('class', 'form-check-input')
                continue
            classe = 'form-select' if isinstance(widget, forms.Select) else 'form-control'
            widget.attrs.setdefault('class', classe)
            if nom in self.autocomplete:
                widget.attrs.setdefault('autocomplete', self.autocomplete[nom])
            if isinstance(widget, forms.Textarea):
                widget.attrs.setdefault('rows', 5)

    def full_clean(self):
        super().full_clean()
        # Accessibilité : relier chaque champ en erreur à son message.
        for nom in self.errors:
            if nom in self.fields:
                attrs = self.fields[nom].widget.attrs
                attrs['aria-invalid'] = 'true'
                attrs['aria-describedby'] = f'{self[nom].auto_id}_erreur'

    @property
    def est_spam(self):
        return bool(self.cleaned_data.get('site_web'))

    def clean_nom(self):
        return self.cleaned_data['nom'].strip()

    def clean_telephone(self):
        telephone = (self.cleaned_data.get('telephone') or '').strip()
        if telephone and not _TELEPHONE.match(telephone):
            raise forms.ValidationError(
                'Numéro invalide. Exemple : +226 25 65 53 95'
            )
        return telephone

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()
