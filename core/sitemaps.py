from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from actualites.models import Article
from formations.models import Formation
from poles.models import Pole
from realisations.models import Realisation


class PagesStatiquesSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.8

    def items(self):
        return [
            'core:accueil', 'core:groupe', 'poles:liste', 'realisations:liste',
            'actualites:liste', 'formations:liste', 'wadjo_tv',
            'contact:contact', 'contact:devis', 'core:confidentialite',
        ]

    def location(self, item):
        return reverse(item)


class PoleSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.7

    def items(self):
        return Pole.objects.filter(actif=True).order_by('ordre')

    def lastmod(self, obj):
        return obj.updated_at


class RealisationSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.6

    def items(self):
        return Realisation.objects.filter(actif=True).order_by('-annee')

    def lastmod(self, obj):
        return obj.updated_at


class ArticleSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.6

    def items(self):
        return Article.objects.filter(statut='publie').order_by('-date_publication')

    def lastmod(self, obj):
        return obj.updated_at


class FormationSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.6

    def items(self):
        return Formation.objects.filter(statut__in=('disponible', 'complet', 'bientot'))

    def lastmod(self, obj):
        return obj.updated_at


SITEMAPS = {
    'pages': PagesStatiquesSitemap,
    'poles': PoleSitemap,
    'realisations': RealisationSitemap,
    'actualites': ArticleSitemap,
    'formations': FormationSitemap,
}
