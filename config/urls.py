import re

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.views.static import serve

from core.sitemaps import SITEMAPS
from core.views import robots_txt
from poles.views import wadjo_tv

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('poles/', include('poles.urls')),
    path('realisations/', include('realisations.urls')),
    path('actualites/', include('actualites.urls')),
    path('contact/', include('contact.urls')),
    path('formations/', include('formations.urls')),
    path('wadjo-tv/', wadjo_tv, name='wadjo_tv'),
    path('ckeditor/', include('ckeditor_uploader.urls')),
    path('sitemap.xml', sitemap, {'sitemaps': SITEMAPS}, name='sitemap'),
    path('robots.txt', robots_txt, name='robots_txt'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.SERVE_MEDIA:
    # static() ne fait rien hors DEBUG : route explicite pour les hébergements
    # où le serveur web ne peut pas servir /media/ (o2switch / Passenger).
    urlpatterns += [
        re_path(
            r'^%s(?P<path>.*)$' % re.escape(settings.MEDIA_URL.lstrip('/')),
            serve, {'document_root': settings.MEDIA_ROOT},
        ),
    ]

# Personnalisation de l'administration
admin.site.site_header = 'Groupe OLOUSTREAM — Administration'
admin.site.site_title = 'OLOUSTREAM Admin'
admin.site.index_title = 'Tableau de bord'

# Pages d'erreur personnalisées
handler404 = 'core.views.page_404'
handler500 = 'core.views.page_500'
