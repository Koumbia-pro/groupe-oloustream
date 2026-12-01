from django.contrib import admin

from core.admin_utils import apercu_image

from .models import Article, CategorieArticle


@admin.register(CategorieArticle)
class CategorieArticleAdmin(admin.ModelAdmin):
    list_display = ['nom', 'couleur', 'ordre']
    list_editable = ['ordre']
    prepopulated_fields = {'slug': ('nom',)}


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['apercu', 'titre', 'categorie', 'statut', 'en_vedette', 'vues',
                    'date_publication']
    list_display_links = ['apercu', 'titre']
    list_editable = ['statut', 'en_vedette']
    list_filter = ['statut', 'categorie', 'en_vedette']
    search_fields = ['titre', 'resume']
    prepopulated_fields = {'slug': ('titre',)}
    list_select_related = ['categorie']
    date_hierarchy = 'date_publication'
    readonly_fields = ['vues', 'date_publication', 'updated_at']
    view_on_site = True

    def save_model(self, request, obj, form, change):
        if not obj.auteur_id:
            obj.auteur = request.user
        super().save_model(request, obj, form, change)

    @admin.display(description='Image')
    def apercu(self, obj):
        return apercu_image(obj.image_principale)
