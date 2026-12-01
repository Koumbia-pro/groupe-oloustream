from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('groupe/', views.groupe, name='groupe'),
    path('confidentialite/', views.confidentialite, name='confidentialite'),
]
