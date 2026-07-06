from django.urls import path
from . import views

app_name = 'realisations'

urlpatterns = [
    path('', views.realisations_liste, name='liste'),
    path('<slug:slug>/', views.realisation_detail, name='detail'),
]