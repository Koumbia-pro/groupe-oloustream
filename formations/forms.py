from django import forms

from core.forms import FormulairePublic

from .models import InscriptionFormation


class InscriptionForm(FormulairePublic):
    class Meta:
        model = InscriptionFormation
        fields = ['prenom', 'nom', 'email', 'telephone', 'organisation', 'message']
        labels = {
            'prenom': 'Prénom',
            'nom': 'Nom',
            'email': 'E-mail',
            'telephone': 'Téléphone',
            'organisation': 'Organisation (facultatif)',
            'message': 'Question ou précision (facultatif)',
        }
        help_texts = {'message': ''}
        widgets = {'message': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, formation=None, **kwargs):
        self.formation = formation
        super().__init__(*args, **kwargs)

    def clean(self):
        donnees = super().clean()
        email = donnees.get('email')
        if self.formation and email and InscriptionFormation.objects.filter(
            formation=self.formation, email__iexact=email,
        ).exclude(statut='annule').exists():
            raise forms.ValidationError(
                'Une inscription avec cette adresse e-mail existe déjà pour cette formation. '
                'Notre équipe vous recontactera très vite.'
            )
        return donnees

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.formation = self.formation
        if commit:
            instance.save()
        return instance
