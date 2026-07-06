from django.contrib import admin
from .models import CategorieRealisation, Realisation, ImageRealisation


class ImageRealisationInline(admin.TabularInline):
    model = ImageRealisation
    extra = 3


@admin.register(CategorieRealisation)
class CategorieRealisationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'ordre']
    list_editable = ['ordre']
    prepopulated_fields = {'slug': ('nom',)}


@admin.register(Realisation)
class RealisationAdmin(admin.ModelAdmin):
    list_display = ['titre', 'client', 'pole', 'annee',
                   'en_vedette', 'actif']
    list_editable = ['en_vedette', 'actif']
    list_filter = ['pole', 'annee', 'actif']
    prepopulated_fields = {'slug': ('titre',)}
    inlines = [ImageRealisationInline]