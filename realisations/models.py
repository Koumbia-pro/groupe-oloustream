from django.db import models
from django.urls import reverse
from ckeditor.fields import RichTextField
from poles.models import Pole
from core.utils import url_integration_video


class CategorieRealisation(models.Model):
    """Catégories de réalisations"""
    
    nom = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    icone = models.CharField(max_length=100, blank=True)
    ordre = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Catégorie de réalisation"
        verbose_name_plural = "Catégories de réalisations"

    def __str__(self):
        return self.nom


class Realisation(models.Model):
    """Réalisations et portfolio du groupe"""
    
    # Identification
    titre = models.CharField(max_length=300)
    slug = models.SlugField(unique=True)
    client = models.CharField(
        max_length=200,
        help_text="Nom du client ou secteur"
    )
    pole = models.ForeignKey(
        Pole,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='realisations'
    )
    categorie = models.ForeignKey(
        CategorieRealisation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='realisations'
    )
    
    # Contenu
    description_courte = models.TextField(
        help_text="Description courte pour les cartes"
    )
    description_longue = RichTextField(
        blank=True,
        help_text="Description détaillée de la réalisation"
    )
    resultat = models.TextField(
        blank=True,
        help_text="Résultats obtenus"
    )
    
    # Images
    image_principale = models.ImageField(
        upload_to='realisations/images/',
        help_text="Image principale de la réalisation"
    )
    
    # Vidéo optionnelle
    url_video = models.URLField(
        blank=True,
        null=True,
        help_text="Lien vers une vidéo de la réalisation"
    )
    
    # Informations
    annee = models.PositiveIntegerField(
        help_text="Année de réalisation"
    )
    lieu = models.CharField(max_length=200, blank=True)
    
    # État
    en_vedette = models.BooleanField(
        default=False,
        help_text="Afficher sur la page d'accueil"
    )
    actif = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-annee', '-created_at']
        verbose_name = "Réalisation"
        verbose_name_plural = "Réalisations"

    def __str__(self):
        return f"{self.titre} - {self.client}"
    
    def get_absolute_url(self):
        return reverse('realisations:detail', kwargs={'slug': self.slug})

    def get_video_embed_url(self):
        return url_integration_video(self.url_video)


class ImageRealisation(models.Model):
    """Galerie d'images pour une réalisation"""
    
    realisation = models.ForeignKey(
        Realisation,
        on_delete=models.CASCADE,
        related_name='galerie'
    )
    image = models.ImageField(upload_to='realisations/galerie/')
    legende = models.CharField(max_length=300, blank=True)
    ordre = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Image de réalisation"
        verbose_name_plural = "Galerie de réalisation"

    def __str__(self):
        return f"Image {self.ordre} - {self.realisation.titre}"