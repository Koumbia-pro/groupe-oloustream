from django.urls import path
from . import views

app_name = 'actualites'

urlpatterns = [
    path('', views.actualites_liste, name='liste'),
    path('categorie/<slug:slug>/', views.categorie_articles, name='categorie'),
    path('<slug:slug>/', views.article_detail, name='detail'),
]
