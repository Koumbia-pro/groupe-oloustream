from django.contrib import admin

from core.admin_utils import apercu_image

from .models import CategorieRealisation, ImageRealisation, Realisation


class ImageRealisationInline(admin.TabularInline):
    model = ImageRealisation
    extra = 1
    fields = ['apercu', 'image', 'legende', 'ordre']
    readonly_fields = ['apercu']

    @admin.display(description='Aperçu')
    def apercu(self, obj):
        return apercu_image(obj.image)


@admin.register(CategorieRealisation)
class CategorieRealisationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'icone', 'ordre']
    list_editable = ['ordre']
    prepopulated_fields = {'slug': ('nom',)}


@admin.register(Realisation)
class RealisationAdmin(admin.ModelAdmin):
    list_display = ['apercu', 'titre', 'client', 'pole', 'categorie', 'annee',
                    'en_vedette', 'actif']
    list_display_links = ['apercu', 'titre']
    list_editable = ['en_vedette', 'actif']
    list_filter = ['pole', 'categorie', 'annee', 'en_vedette', 'actif']
    search_fields = ['titre', 'client', 'description_courte', 'lieu']
    list_select_related = ['pole', 'categorie']
    prepopulated_fields = {'slug': ('titre',)}
    inlines = [ImageRealisationInline]

    @admin.display(description='Image')
    def apercu(self, obj):
        return apercu_image(obj.image_principale)
