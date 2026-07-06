from django.urls import path
from . import views

app_name = 'formations'

urlpatterns = [
    path('', views.formations_liste, name='liste'),
    path('<slug:slug>/', views.formation_detail, name='detail'),
]