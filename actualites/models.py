from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from ckeditor.fields import RichTextField


class CategorieArticle(models.Model):
    """Catégories d'articles du blog"""
    
    nom = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    couleur = models.CharField(
        max_length=7,
        default="#8B0000",
        help_text="Couleur de la catégorie ex: #8B0000"
    )
    icone = models.CharField(
        max_length=100,
        blank=True,
        help_text="Classe Bootstrap Icons"
    )
    ordre = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Catégorie d'article"
        verbose_name_plural = "Catégories d'articles"

    def __str__(self):
        return self.nom
    
    def get_absolute_url(self):
        return reverse('actualites:categorie', kwargs={'slug': self.slug})


class Article(models.Model):
    """Articles du blog / actualités"""
    
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('publie', 'Publié'),
        ('archive', 'Archivé'),
    ]
    
    # Identification
    titre = models.CharField(max_length=300)
    slug = models.SlugField(unique=True)
    categorie = models.ForeignKey(
        CategorieArticle,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='articles'
    )
    auteur = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    # Contenu
    resume = models.TextField(
        max_length=500,
        help_text="Résumé affiché dans les listes et cartes"
    )
    contenu = RichTextField()
    
    # Images
    image_principale = models.ImageField(
        upload_to='actualites/images/',
        help_text="Image principale de l'article"
    )
    
    # SEO
    meta_description = models.CharField(
        max_length=160,
        blank=True
    )
    
    # État
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='brouillon'
    )
    en_vedette = models.BooleanField(
        default=False,
        help_text="Afficher en page d'accueil"
    )
    
    # Compteurs
    vues = models.PositiveIntegerField(default=0)
    
    # Timestamps
    date_publication = models.DateTimeField(
        auto_now_add=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_publication']
        verbose_name = "Article"
        verbose_name_plural = "Articles"

    def __str__(self):
        return self.titre
    
    def get_absolute_url(self):
        return reverse('actualites:detail', kwargs={'slug': self.slug})
    
    def incrementer_vues(self):
        self.vues += 1
        self.save(update_fields=['vues'])