from django.db import models
from django.urls import reverse
from ckeditor.fields import RichTextField


class CategorieFormation(models.Model):
    """Catégories de formations"""
    
    nom = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    icone = models.CharField(max_length=100, blank=True)
    ordre = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Catégorie de formation"
        verbose_name_plural = "Catégories de formations"

    def __str__(self):
        return self.nom


class Formation(models.Model):
    """Formations de l'Expertia Academy"""
    
    NIVEAU_CHOICES = [
        ('debutant', 'Débutant'),
        ('intermediaire', 'Intermédiaire'),
        ('avance', 'Avancé'),
        ('tous', 'Tous niveaux'),
    ]
    
    FORMAT_CHOICES = [
        ('presentiel', 'Présentiel'),
        ('enligne', 'En ligne'),
        ('hybride', 'Hybride'),
    ]
    
    STATUT_CHOICES = [
        ('disponible', 'Disponible'),
        ('complet', 'Complet'),
        ('bientot', 'Bientôt disponible'),
        ('archive', 'Archivé'),
    ]
    
    # Identification
    titre = models.CharField(max_length=300)
    slug = models.SlugField(unique=True)
    categorie = models.ForeignKey(
        CategorieFormation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='formations'
    )
    
    # Contenu
    description_courte = models.TextField(
        help_text="Description courte pour les cartes"
    )
    description_longue = RichTextField(
        help_text="Description complète de la formation"
    )
    programme = RichTextField(
        blank=True,
        help_text="Programme détaillé et modules"
    )
    objectifs = RichTextField(
        blank=True,
        help_text="Objectifs pédagogiques"
    )
    public_cible = models.TextField(
        blank=True,
        help_text="À qui s'adresse cette formation ?"
    )
    prerequis = models.TextField(
        blank=True,
        help_text="Prérequis nécessaires"
    )
    
    # Informations pratiques
    duree = models.CharField(
        max_length=100,
        help_text="Ex: 3 jours, 2 semaines"
    )
    niveau = models.CharField(
        max_length=20,
        choices=NIVEAU_CHOICES,
        default='tous'
    )
    format_formation = models.CharField(
        max_length=20,
        choices=FORMAT_CHOICES,
        default='presentiel'
    )
    nb_participants_max = models.PositiveIntegerField(
        default=20,
        help_text="Nombre maximum de participants"
    )
    
    # Tarifs
    prix = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        blank=True,
        null=True,
        help_text="Prix en FCFA"
    )
    prix_entreprise = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        blank=True,
        null=True,
        help_text="Prix pour les entreprises"
    )
    
    # Images
    image = models.ImageField(
        upload_to='formations/images/',
        blank=True,
        null=True
    )
    
    # Certification
    certifiante = models.BooleanField(
        default=False,
        help_text="Formation certifiante ?"
    )
    certificat_description = models.CharField(
        max_length=300,
        blank=True
    )
    
    # État
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='disponible'
    )
    en_vedette = models.BooleanField(
        default=False,
        help_text="Mettre en avant sur la page formations"
    )
    ordre = models.PositiveIntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['ordre', '-created_at']
        verbose_name = "Formation"
        verbose_name_plural = "Formations"

    def __str__(self):
        return self.titre
    
    def get_absolute_url(self):
        return reverse('formations:detail', kwargs={'slug': self.slug})
    
    def get_prix_formate(self):
        """Retourne le prix formaté avec séparateurs"""
        if self.prix:
            return f"{int(self.prix):,} FCFA".replace(',', '\u202f')
        return "Sur devis"

    def get_prix_entreprise_formate(self):
        if self.prix_entreprise:
            return f"{int(self.prix_entreprise):,} FCFA".replace(',', '\u202f')
        return ""


class InscriptionFormation(models.Model):
    """Inscriptions aux formations"""
    
    formation = models.ForeignKey(
        Formation,
        on_delete=models.CASCADE,
        related_name='inscriptions'
    )
    
    # Informations participant
    nom = models.CharField(max_length=200)
    prenom = models.CharField(max_length=200)
    email = models.EmailField()
    telephone = models.CharField(max_length=50)
    organisation = models.CharField(max_length=200, blank=True)
    
    # Informations complémentaires
    message = models.TextField(
        blank=True,
        help_text="Message ou question complémentaire"
    )
    
    # Gestion
    statut = models.CharField(
        max_length=20,
        default='en_attente',
        choices=[
            ('en_attente', 'En attente'),
            ('confirme', 'Confirmé'),
            ('annule', 'Annulé'),
            ('termine', 'Terminé'),
        ]
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Inscription"
        verbose_name_plural = "Inscriptions aux formations"

    def __str__(self):
        return f"{self.prenom} {self.nom} - {self.formation.titre}"