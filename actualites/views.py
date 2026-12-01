from django.core.paginator import Paginator
from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, render

from .models import Article, CategorieArticle


def _categories():
    return (
        CategorieArticle.objects
        .annotate(nb=Count('articles', filter=Q(articles__statut='publie')))
        .filter(nb__gt=0)
        .order_by('ordre')
    )


def _articles_publies():
    return (
        Article.objects.filter(statut='publie')
        .select_related('categorie')
        .order_by('-date_publication')
    )


def actualites_liste(request, categorie=None):
    """Liste des articles publiés, avec filtre par catégorie et recherche."""
    articles = _articles_publies()
    recherche = request.GET.get('q', '').strip()

    if categorie is None and request.GET.get('categorie'):
        categorie = CategorieArticle.objects.filter(slug=request.GET['categorie']).first()
    if categorie:
        articles = articles.filter(categorie=categorie)
    if recherche:
        articles = articles.filter(
            Q(titre__icontains=recherche) | Q(resume__icontains=recherche)
        )

    article_vedette = None
    if not categorie and not recherche and not request.GET.get('page'):
        article_vedette = articles.filter(en_vedette=True).first()
        if article_vedette:
            articles = articles.exclude(pk=article_vedette.pk)

    page_obj = Paginator(articles, 9).get_page(request.GET.get('page'))

    return render(request, 'actualites/liste.html', {
        'page_obj': page_obj,
        'categories': _categories(),
        'categorie': categorie,
        'recherche': recherche,
        'article_vedette': article_vedette,
        'titre_page': f'Actualités — {categorie.nom}' if categorie else 'Actualités',
    })


def categorie_articles(request, slug):
    categorie = get_object_or_404(CategorieArticle, slug=slug)
    return actualites_liste(request, categorie=categorie)


def article_detail(request, slug):
    """Article complet. Les membres de l'équipe peuvent prévisualiser les brouillons."""
    filtre = {} if request.user.is_staff else {'statut': 'publie'}
    article = get_object_or_404(
        Article.objects.select_related('categorie', 'auteur'), slug=slug, **filtre
    )

    if article.statut == 'publie':
        # Incrément atomique : pas de perte en cas de visites simultanées.
        Article.objects.filter(pk=article.pk).update(vues=F('vues') + 1)

    articles_similaires = _articles_publies().exclude(pk=article.pk)
    if article.categorie_id:
        articles_similaires = articles_similaires.filter(categorie_id=article.categorie_id)

    return render(request, 'actualites/detail.html', {
        'article': article,
        'articles_recents': _articles_publies().exclude(pk=article.pk)[:4],
        'articles_similaires': articles_similaires[:3],
        'categories': _categories(),
        'titre_page': article.titre,
    })
