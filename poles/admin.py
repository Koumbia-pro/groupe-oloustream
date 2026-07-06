from django.contrib import admin
from .models import Pole, ServicePole, VideoWadjoTV


class ServicePoleInline(admin.TabularInline):
    model = ServicePole
    extra = 3
    fields = ['nom', 'description', 'icone', 'ordre', 'actif']


@admin.register(Pole)
class PoleAdmin(admin.ModelAdmin):
    list_display = ['nom', 'code', 'ordre', 'actif', 'en_vedette']
    list_editable = ['ordre', 'actif', 'en_vedette']
    list_filter = ['actif', 'code']
    prepopulated_fields = {'slug': ('nom',)}
    inlines = [ServicePoleInline]
    fieldsets = (
        ('Identification', {
            'fields': ('code', 'nom', 'slug', 'sous_titre', 'signature')
        }),
        ('Descriptions', {
            'fields': ('description_courte', 'description_longue')
        }),
        ('Design', {
            'fields': ('couleur_principale', 'couleur_secondaire', 'icone')
        }),
        ('Images', {
            'fields': ('logo', 'image_principale', 'image_banniere')
        }),
        ('Liens & Boutons', {
            'fields': ('site_externe', 'bouton1_texte',
                      'bouton2_texte', 'bouton3_texte')
        }),
        ('Configuration', {
            'fields': ('ordre', 'actif', 'en_vedette', 'meta_description')
        }),
    )


@admin.register(VideoWadjoTV)
class VideoWadjoTVAdmin(admin.ModelAdmin):
    list_display = ['titre', 'categorie', 'type_video',
                   'en_vedette', 'actif', 'date_publication']
    list_editable = ['en_vedette', 'actif']
    list_filter = ['categorie', 'type_video', 'actif']