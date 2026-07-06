from django.contrib import admin
from .models import (
    ChiffreCle, Partenaire, SlideHero,
    TemoignageClient, MembreEquipe, InformationGroupe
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
            'fields': ('adresse', 'telephone', 'whatsapp', 'email', 'horaires')
        }),
        ('Localisation', {
            'fields': ('latitude', 'longitude')
        }),
        ('Réseaux Sociaux', {
            'fields': ('facebook', 'youtube', 'instagram',
                      'linkedin', 'twitter', 'tiktok')
        }),
        ('SEO', {
            'fields': ('meta_description',)
        }),
    )


@admin.register(ChiffreCle)
class ChiffreCleAdmin(admin.ModelAdmin):
    list_display = ['label', 'nombre', 'icone', 'ordre', 'actif']
    list_editable = ['ordre', 'actif']
    list_filter = ['actif']


@admin.register(Partenaire)
class PartenaireAdmin(admin.ModelAdmin):
    list_display = ['nom', 'site_web', 'ordre', 'actif']
    list_editable = ['ordre', 'actif']


@admin.register(SlideHero)
class SlideHeroAdmin(admin.ModelAdmin):
    list_display = ['titre', 'ordre', 'actif']
    list_editable = ['ordre', 'actif']


@admin.register(TemoignageClient)
class TemoignageClientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'poste', 'note', 'ordre', 'actif']
    list_editable = ['ordre', 'actif']


@admin.register(MembreEquipe)
class MembreEquipeAdmin(admin.ModelAdmin):
    list_display = ['nom', 'poste', 'pole', 'ordre', 'actif']
    list_editable = ['ordre', 'actif']
    list_filter = ['pole', 'actif']