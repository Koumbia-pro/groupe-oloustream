from django.contrib import admin
from django.db.models import Count, Q

from core.admin_utils import apercu_image

from .models import CategorieFormation, Formation, InscriptionFormation


@admin.register(CategorieFormation)
class CategorieFormationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'icone', 'ordre']
    list_editable = ['ordre']
    prepopulated_fields = {'slug': ('nom',)}


class InscriptionInline(admin.TabularInline):
    model = InscriptionFormation
    extra = 0
    fields = ['prenom', 'nom', 'email', 'telephone', 'statut', 'created_at']
    readonly_fields = ['prenom', 'nom', 'email', 'telephone', 'created_at']
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    list_display = ['apercu', 'titre', 'categorie', 'duree', 'niveau', 'format_formation',
                    'statut', 'en_vedette', 'nb_inscriptions']
    list_display_links = ['apercu', 'titre']
    list_editable = ['statut', 'en_vedette']
    list_filter = ['statut', 'categorie', 'niveau', 'format_formation', 'certifiante']
    search_fields = ['titre', 'description_courte']
    prepopulated_fields = {'slug': ('titre',)}
    list_select_related = ['categorie']
    inlines = [InscriptionInline]
    fieldsets = (
        ('Identification', {'fields': ('titre', 'slug', 'categorie', 'image')}),
        ('Contenu', {'fields': ('description_courte', 'description_longue', 'objectifs',
                                'programme', 'public_cible', 'prerequis')}),
        ('Informations pratiques', {'fields': ('duree', 'niveau', 'format_formation',
                                               'nb_participants_max')}),
        ('Tarifs', {'fields': ('prix', 'prix_entreprise')}),
        ('Certification', {'fields': ('certifiante', 'certificat_description')}),
        ('Publication', {'fields': ('statut', 'en_vedette', 'ordre')}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _nb_inscriptions=Count('inscriptions', filter=~Q(inscriptions__statut='annule'))
        )

    @admin.display(description='Inscriptions', ordering='_nb_inscriptions')
    def nb_inscriptions(self, obj):
        return obj._nb_inscriptions

    @admin.display(description='Image')
    def apercu(self, obj):
        return apercu_image(obj.image)


@admin.register(InscriptionFormation)
class InscriptionFormationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prenom', 'email', 'telephone', 'formation', 'statut', 'created_at']
    list_editable = ['statut']
    list_filter = ['statut', 'formation', 'created_at']
    search_fields = ['nom', 'prenom', 'email', 'organisation', 'formation__titre']
    list_select_related = ['formation']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at', 'updated_at']
