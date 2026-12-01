from django import forms
from django.utils import timezone

from core.forms import FormulairePublic

from .models import DemandeDevis, MessageContact


class ContactForm(FormulairePublic):
    class Meta:
        model = MessageContact
        fields = ['nom', 'prenom', 'email', 'telephone', 'organisation',
                  'objet', 'sujet', 'message']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'E-mail',
            'telephone': 'Téléphone',
            'organisation': 'Organisation / entreprise',
            'objet': 'Votre demande concerne',
            'sujet': 'Sujet',
            'message': 'Votre message',
        }
        widgets = {
            'message': forms.Textarea(attrs={
                'placeholder': 'Décrivez votre projet, vos besoins, vos délais…',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sujet'].required = False
        if 'objet' not in self.initial:
            self.fields['objet'].initial = None  # afficher « Choisissez un sujet »
        self.fields['objet'].choices = [('', 'Choisissez un sujet')] + [
            c for c in self.fields['objet'].choices if c[0]
        ]

    def clean_message(self):
        message = self.cleaned_data['message'].strip()
        if len(message) < 10:
            raise forms.ValidationError('Votre message est un peu court (10 caractères minimum).')
        return message

    def clean(self):
        donnees = super().clean()
        if not donnees.get('sujet') and donnees.get('objet'):
            donnees['sujet'] = dict(MessageContact.OBJET_CHOICES).get(donnees['objet'], 'Contact')
        return donnees

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.consentement = True
        if not instance.sujet:
            instance.sujet = instance.get_objet_display()
        if commit:
            instance.save()
        return instance


class DevisForm(FormulairePublic):
    class Meta:
        model = DemandeDevis
        fields = ['nom', 'prenom', 'email', 'telephone', 'organisation',
                  'service', 'description_projet', 'date_souhaitee', 'lieu', 'budget']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'E-mail',
            'telephone': 'Téléphone',
            'organisation': 'Organisation / entreprise',
            'service': 'Prestation souhaitée',
            'description_projet': 'Décrivez votre projet',
            'date_souhaitee': 'Date souhaitée',
            'lieu': 'Lieu de la prestation',
            'budget': 'Budget indicatif',
        }
        widgets = {
            'date_souhaitee': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'description_projet': forms.Textarea(attrs={
                'placeholder': 'Contexte, objectifs, public visé, contraintes…',
            }),
        }
        help_texts = {
            'description_projet': '',
            'date_souhaitee': '',
            'lieu': '',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['service'].choices = [('', 'Choisissez une prestation')] + [
            c for c in self.fields['service'].choices if c[0]
        ]

    def clean_date_souhaitee(self):
        date = self.cleaned_data.get('date_souhaitee')
        if date and date < timezone.localdate():
            raise forms.ValidationError('La date souhaitée ne peut pas être dans le passé.')
        return date

    def clean_description_projet(self):
        texte = self.cleaned_data['description_projet'].strip()
        if len(texte) < 20:
            raise forms.ValidationError('Merci de décrire votre projet en quelques phrases (20 caractères minimum).')
        return texte
