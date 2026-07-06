from django.contrib import admin
from .models import CategorieFormation, Formation, InscriptionFormation


@admin.register(CategorieFormation)
class CategorieFormationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'ordre']
    list_editable = ['ordre']
    prepopulated_fields = {'slug': ('nom',)}


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    list_display = ['titre', 'categorie', 'duree', 'niveau',
                   'statut', 'en_vedette', 'certifiante']
    list_editable = ['statut', 'en_vedette']
    list_filter = ['statut', 'categorie', 'niveau', 'certifiante']
    prepopulated_fields = {'slug': ('titre',)}


@admin.register(InscriptionFormation)
class InscriptionFormationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prenom', 'email', 'formation', 'statut', 'created_at']
    list_editable = ['statut']
    list_filter = ['statut', 'formation']