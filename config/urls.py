from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('poles/', include('poles.urls')),
    path('realisations/', include('realisations.urls')),
    path('actualites/', include('actualites.urls')),
    path('contact/', include('contact.urls')),
    path('formations/', include('formations.urls')),
    path('ckeditor/', include('ckeditor_uploader.urls')),
    # Route directe pour Wadjo TV
    path('wadjo-tv/', TemplateView.as_view(template_name='wadjo/wadjo_tv.html'), name='wadjo_tv'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Personnaliser l'admin
admin.site.site_header = "Groupe OLOUSTREAM - Administration"
admin.site.site_title = "OLOUSTREAM Admin"
admin.site.index_title = "Tableau de bord"

# Pages d'erreur personnalisées
handler404 = 'core.views.page_404'
handler500 = 'core.views.page_500'