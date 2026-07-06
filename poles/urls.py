from django.urls import path
from . import views

app_name = 'poles'

urlpatterns = [
    path('', views.poles_liste, name='liste'),
    path('<slug:slug>/', views.pole_detail, name='detail'),
]