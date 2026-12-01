from django.db import models
from django.urls import reverse
from ckeditor.fields import RichTextField

from core.utils import extraire_id_youtube, url_integration_video


class Pole(models.Model):
    """Les pôles du Groupe OLOUSTREAM"""
    
    POLES_CHOICES = [
        ('oloustream', 'OLOUSTREAM'),
        ('lagazelle', 'LA GAZELLE'),
        ('wadjotv', 'WADJO TV'),
        ('sentrio', 'SENTRIO'),
        ('expertia', 'EXPERTIA ACADEMY'),
    ]
    
    # Identification
    code = models.CharField(
        max_length=20,
        choices=POLES_CHOICES,
        unique=True
    )
    nom = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    sous_titre = models.CharField(
        max_length=300,
        help_text="Ex: Production Audiovisuelle & Diffusion Numérique"
    )
    signature = models.CharField(
        max_length=300,
        help_text="Ex: Produire l'impact. Diffuser sans limite."
    )
    
    # Descriptions
    description_courte = models.TextField(
        help_text="Description courte pour les cartes en page d'accueil"
    )
    description_longue = RichTextField(
        help_text="Description complète pour la page détail du pôle"
    )
    
    # Design
    couleur_principale = models.CharField(
        max_length=7,
        default="#8B0000",
        help_text="Code couleur hex ex: #8B0000"
    )
    couleur_secondaire = models.CharField(
        max_length=7,
        default="#2C2C2C",
        help_text="Code couleur hex"
    )
    icone = models.CharField(
        max_length=100,
        help_text="Classe Bootstrap Icons ex: bi-camera-video"
    )
    
    # Images
    logo = models.ImageField(
        upload_to='poles/logos/',
        blank=True,
        null=True
    )
    image_principale = models.ImageField(
        upload_to='poles/images/',
        blank=True,
        null=True,
        help_text="Image principale du pôle"
    )
    image_banniere = models.ImageField(
        upload_to='poles/bannieres/',
        blank=True,
        null=True,
        help_text="Bannière en haut de la page détail"
    )
    
    # Liens
    site_externe = models.URLField(
        blank=True,
        null=True,
        help_text="URL du site web propre au pôle si existant"
    )
    
    # Boutons d'action
    bouton1_texte = models.CharField(
        max_length=50,
        default="Découvrir"
    )
    bouton2_texte = models.CharField(
        max_length=50,
        default="Demander un devis"
    )
    bouton3_texte = models.CharField(
        max_length=50,
        blank=True
    )
    
    # SEO
    meta_description = models.CharField(
        max_length=160,
        blank=True
    )
    
    # État
    ordre = models.PositiveIntegerField(default=0)
    actif = models.BooleanField(default=True)
    en_vedette = models.BooleanField(
        default=False,
        help_text="Mettre en avant sur la page d'accueil"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Pôle"
        verbose_name_plural = "Pôles du Groupe"

    def __str__(self):
        return self.nom
    
    def get_absolute_url(self):
        return reverse('poles:detail', kwargs={'slug': self.slug})


class ServicePole(models.Model):
    """Services offerts par chaque pôle"""
    
    pole = models.ForeignKey(
        Pole,
        on_delete=models.CASCADE,
        related_name='services'
    )
    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    icone = models.CharField(
        max_length=100,
        help_text="Classe Bootstrap Icons",
        blank=True
    )
    image = models.ImageField(
        upload_to='services/',
        blank=True,
        null=True
    )
    ordre = models.PositiveIntegerField(default=0)
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Service"
        verbose_name_plural = "Services"

    def __str__(self):
        return f"{self.pole.nom} - {self.nom}"


class VideoWadjoTV(models.Model):
    """Vidéos de Wadjo TV"""
    
    TYPE_CHOICES = [
        ('youtube', 'YouTube'),
        ('facebook', 'Facebook'),
        ('vimeo', 'Vimeo'),
        ('autre', 'Autre'),
    ]
    
    CATEGORIE_CHOICES = [
        ('emission', 'Émission Web'),
        ('interview', 'Interview'),
        ('reportage', 'Reportage'),
        ('capsule', 'Capsule Inspirante'),
        ('portrait', 'Portrait Entrepreneur'),
        ('jeunesse', 'Jeunesse & Femmes'),
        ('special', 'Programme Spécial'),
        ('live', 'Live & Rediffusion'),
    ]
    
    titre = models.CharField(max_length=300)
    categorie = models.CharField(
        max_length=50,
        choices=CATEGORIE_CHOICES,
        default='emission'
    )
    type_video = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='youtube'
    )
    url_video = models.URLField(
        help_text="URL complète de la vidéo YouTube/Facebook"
    )
    video_id = models.CharField(
        max_length=100,
        help_text="ID de la vidéo YouTube ex: dQw4w9WgXcQ",
        blank=True
    )
    thumbnail = models.ImageField(
        upload_to='wadjo/thumbnails/',
        blank=True,
        null=True,
        help_text="Miniature de la vidéo (auto si YouTube)"
    )
    description = models.TextField(blank=True)
    duree = models.CharField(
        max_length=20,
        blank=True,
        help_text="Ex: 45:30"
    )
    
    # État
    en_vedette = models.BooleanField(
        default=False,
        help_text="Afficher sur la page d'accueil"
    )
    actif = models.BooleanField(default=True)
    ordre = models.PositiveIntegerField(default=0)
    
    # Timestamps
    date_publication = models.DateField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_publication', 'ordre']
        verbose_name = "Vidéo Wadjo TV"
        verbose_name_plural = "Vidéos Wadjo TV"

    def __str__(self):
        return self.titre
    
    def save(self, *args, **kwargs):
        # Renseigner automatiquement l'identifiant YouTube à partir de l'URL
        if not self.video_id:
            youtube_id = extraire_id_youtube(self.url_video)
            if youtube_id:
                self.video_id = youtube_id
                self.type_video = 'youtube'
        super().save(*args, **kwargs)

    def get_embed_url(self):
        """URL intégrable dans une iframe, ou None si la plateforme n'est pas gérée."""
        if self.type_video == 'youtube' and self.video_id:
            return f"https://www.youtube-nocookie.com/embed/{self.video_id}?rel=0&autoplay=1"
        return url_integration_video(self.url_video)

    def get_thumbnail_url(self):
        """Miniature téléversée, sinon miniature YouTube automatique."""
        if self.thumbnail:
            return self.thumbnail.url
        if self.type_video == 'youtube' and self.video_id:
            return f"https://i.ytimg.com/vi/{self.video_id}/hqdefault.jpg"
        return None
