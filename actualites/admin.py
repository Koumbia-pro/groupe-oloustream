from django.contrib import admin
from .models import CategorieArticle, Article


@admin.register(CategorieArticle)
class CategorieArticleAdmin(admin.ModelAdmin):
    list_display = ['nom', 'couleur', 'ordre']
    list_editable = ['ordre']
    prepopulated_fields = {'slug': ('nom',)}


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['titre', 'categorie', 'statut',
                   'en_vedette', 'vues', 'date_publication']
    list_editable = ['statut', 'en_vedette']
    list_filter = ['statut', 'categorie', 'en_vedette']
    prepopulated_fields = {'slug': ('titre',)}
    search_fields = ['titre', 'resume']