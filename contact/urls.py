from django.urls import path
from . import views

app_name = 'contact'

urlpatterns = [
    path('', views.contact, name='contact'),
    path('devis/', views.devis, name='devis'),
    path('merci/', views.contact_merci, name='merci'),
]
