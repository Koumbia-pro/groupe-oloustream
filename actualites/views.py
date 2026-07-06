from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from .models import Article, CategorieArticle


def actualites_liste(request):
    """Liste des articles publiés"""

    articles = Article.objects.filter(
        statut='publie'
    ).order_by('-date_publication')

    # Filtre par catégorie
    categorie_filtre = request.GET.get('categorie', '')
    if categorie_filtre:
        articles = articles.filter(categorie__slug=categorie_filtre)

    # Article en vedette
    article_vedette = Article.objects.filter(
        statut='publie',
        en_vedette=True
    ).first()

    # Pagination
    paginator = Paginator(articles, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Catégories
    categories = CategorieArticle.objects.all().order_by('ordre')

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'categorie_filtre': categorie_filtre,
        'article_vedette': article_vedette,
        'titre_page': 'Actualités',
    }
    return render(request, 'actualites/liste.html', context)


def article_detail(request, slug):
    """Détail d'un article"""

    article = get_object_or_404(Article, slug=slug, statut='publie')

    # Incrémenter les vues
    article.incrementer_vues()

    # Articles récents
    articles_recents = Article.objects.filter(
        statut='publie'
    ).exclude(id=article.id).order_by('-date_publication')[:4]

    # Articles de la même catégorie
    articles_similaires = Article.objects.filter(
        statut='publie',
        categorie=article.categorie
    ).exclude(id=article.id).order_by('-date_publication')[:3]

    # Catégories
    categories = CategorieArticle.objects.all().order_by('ordre')

    context = {
        'article': article,
        'articles_recents': articles_recents,
        'articles_similaires': articles_similaires,
        'categories': categories,
        'titre_page': article.titre,
    }
    return render(request, 'actualites/detail.html', context)


def categorie_articles(request, slug):
    """Articles par catégorie"""

    categorie = get_object_or_404(CategorieArticle, slug=slug)
    articles = Article.objects.filter(
        statut='publie',
        categorie=categorie
    ).order_by('-date_publication')

    paginator = Paginator(articles, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = CategorieArticle.objects.all().order_by('ordre')

    context = {
        'page_obj': page_obj,
        'categorie': categorie,
        'categories': categories,
        'titre_page': f'Actualités - {categorie.nom}',
    }
    return render(request, 'actualites/categorie.html', context)