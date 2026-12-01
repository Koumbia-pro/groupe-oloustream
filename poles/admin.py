from django.contrib import admin
from django.utils.html import format_html

from .models import Pole, ServicePole, VideoWadjoTV


class ServicePoleInline(admin.TabularInline):
    model = ServicePole
    extra = 1
    fields = ['nom', 'description', 'icone', 'ordre', 'actif']


@admin.register(Pole)
class PoleAdmin(admin.ModelAdmin):
    list_display = ['nom', 'code', 'couleur', 'ordre', 'actif', 'en_vedette']
    list_editable = ['ordre', 'actif', 'en_vedette']
    list_filter = ['actif', 'code']
    search_fields = ['nom', 'sous_titre']
    prepopulated_fields = {'slug': ('nom',)}
    inlines = [ServicePoleInline]
    view_on_site = True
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
        ('Liens & boutons', {
            'fields': ('site_externe', 'bouton1_texte', 'bouton2_texte', 'bouton3_texte')
        }),
        ('Configuration', {
            'fields': ('ordre', 'actif', 'en_vedette', 'meta_description')
        }),
    )

    @admin.display(description='Couleur')
    def couleur(self, obj):
        return format_html(
            '<span style="display:inline-block;width:22px;height:22px;border-radius:50%;'
            'background:{}"></span>', obj.couleur_principale,
        )


@admin.register(VideoWadjoTV)
class VideoWadjoTVAdmin(admin.ModelAdmin):
    list_display = ['miniature', 'titre', 'categorie', 'type_video', 'duree',
                    'en_vedette', 'actif', 'date_publication']
    list_display_links = ['miniature', 'titre']
    list_editable = ['en_vedette', 'actif']
    list_filter = ['categorie', 'type_video', 'en_vedette', 'actif']
    search_fields = ['titre', 'description']
    date_hierarchy = 'date_publication'
    fields = ['titre', 'categorie', 'url_video', 'type_video', 'video_id', 'thumbnail',
              'description', 'duree', 'en_vedette', 'actif', 'ordre']

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        form.base_fields['video_id'].help_text = (
            'Rempli automatiquement à partir d’une URL YouTube. '
            'Laissez vide si vous n’êtes pas sûr.'
        )
        return form

    @admin.display(description='Miniature')
    def miniature(self, obj):
        url = obj.get_thumbnail_url()
        if not url:
            return '—'
        return format_html(
            '<img src="{}" alt="" style="height:48px;border-radius:4px" />', url
        )
