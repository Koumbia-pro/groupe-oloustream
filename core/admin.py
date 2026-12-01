from django.contrib import admin

from .admin_utils import apercu_image
from .models import (
    ChiffreCle, InformationGroupe, MembreEquipe, Partenaire, SlideHero, TemoignageClient,
)


@admin.register(InformationGroupe)
class InformationGroupeAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Identité', {
            'fields': ('nom', 'slogan', 'logo', 'logo_blanc')
        }),
        ('Descriptions', {
            'fields': ('description_courte', 'description_longue',
                       'histoire', 'vision', 'mission', 'valeurs', 'ambition')
        }),
        ('Contact', {
            'description': 'Ces coordonnées sont utilisées sur tout le site '
                           '(en-tête, pied de page, contact, carte).',
            'fields': ('adresse', 'telephone', 'whatsapp', 'email', 'horaires')
        }),
        ('Localisation', {
            'description': 'Facultatif : coordonnées GPS précises pour la carte '
                           '(sinon la carte utilise l’adresse).',
            'fields': ('latitude', 'longitude')
        }),
        ('Réseaux sociaux', {
            'description': 'Seuls les réseaux renseignés sont affichés sur le site.',
            'fields': ('facebook', 'youtube', 'instagram', 'linkedin', 'twitter', 'tiktok')
        }),
        ('SEO', {
            'fields': ('meta_description',)
        }),
    )

    def has_add_permission(self, request):
        # Fiche unique (singleton)
        return not InformationGroupe.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ChiffreCle)
class ChiffreCleAdmin(admin.ModelAdmin):
    list_display = ['label', 'nombre', 'icone', 'ordre', 'actif']
    list_editable = ['ordre', 'actif']
    list_filter = ['actif']


@admin.register(Partenaire)
class PartenaireAdmin(admin.ModelAdmin):
    list_display = ['apercu', 'nom', 'site_web', 'ordre', 'actif']
    list_display_links = ['apercu', 'nom']
    list_editable = ['ordre', 'actif']
    list_filter = ['actif']
    search_fields = ['nom']

    @admin.display(description='Logo')
    def apercu(self, obj):
        return apercu_image(obj.logo)


@admin.register(SlideHero)
class SlideHeroAdmin(admin.ModelAdmin):
    list_display = ['apercu', 'titre', 'ordre', 'actif']
    list_display_links = ['apercu', 'titre']
    list_editable = ['ordre', 'actif']

    @admin.display(description='Image')
    def apercu(self, obj):
        return apercu_image(obj.image)


@admin.register(TemoignageClient)
class TemoignageClientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'poste', 'note', 'ordre', 'actif']
    list_editable = ['ordre', 'actif']
    list_filter = ['actif', 'note']
    search_fields = ['nom', 'poste', 'texte']


@admin.register(MembreEquipe)
class MembreEquipeAdmin(admin.ModelAdmin):
    list_display = ['apercu', 'nom', 'poste', 'pole', 'ordre', 'actif']
    list_display_links = ['apercu', 'nom']
    list_editable = ['ordre', 'actif']
    list_filter = ['pole', 'actif']
    search_fields = ['nom', 'poste']

    @admin.display(description='Photo')
    def apercu(self, obj):
        return apercu_image(obj.photo)
