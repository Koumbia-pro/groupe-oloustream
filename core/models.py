from django.db import models
from ckeditor.fields import RichTextField


class ChiffreCle(models.Model):
    """Chiffres clés du groupe affichés sur la page d'accueil"""
    
    icone = models.CharField(
        max_length=100,
        help_text="Classe icône Bootstrap Icons ex: bi-camera-video"
    )
    nombre = models.CharField(
        max_length=20,
        help_text="Ex: 500+, 10, 15"
    )
    label = models.CharField(
        max_length=100,
        help_text="Ex: Projets réalisés"
    )
    ordre = models.PositiveIntegerField(default=0)
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Chiffre clé"
        verbose_name_plural = "Chiffres clés"

    def __str__(self):
        return f"{self.nombre} - {self.label}"


class Partenaire(models.Model):
    """Logos des partenaires et clients du groupe"""
    
    nom = models.CharField(max_length=200)
    logo = models.ImageField(
        upload_to='partenaires/',
        help_text="Logo du partenaire (fond transparent recommandé)"
    )
    site_web = models.URLField(blank=True, null=True)
    ordre = models.PositiveIntegerField(default=0)
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Partenaire"
        verbose_name_plural = "Partenaires & Clients"

    def __str__(self):
        return self.nom


class SlideHero(models.Model):
    """Slides de la bannière principale"""
    
    titre = models.CharField(max_length=200)
    sous_titre = models.CharField(max_length=400, blank=True)
    image = models.ImageField(
        upload_to='hero/',
        help_text="Image de fond du slide (1920x1080 recommandé)"
    )
    bouton1_texte = models.CharField(
        max_length=50,
        default="Découvrir nos pôles"
    )
    bouton1_lien = models.CharField(max_length=200, default="/poles/")
    bouton2_texte = models.CharField(
        max_length=50,
        blank=True
    )
    bouton2_lien = models.CharField(
        max_length=200,
        blank=True
    )
    ordre = models.PositiveIntegerField(default=0)
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Slide Hero"
        verbose_name_plural = "Slides Hero"

    def __str__(self):
        return self.titre


class TemoignageClient(models.Model):
    """Témoignages de clients"""
    
    nom = models.CharField(max_length=200)
    poste = models.CharField(
        max_length=200,
        help_text="Ex: Directeur Général - Entreprise XYZ"
    )
    photo = models.ImageField(
        upload_to='temoignages/',
        blank=True,
        null=True
    )
    texte = models.TextField()
    note = models.PositiveIntegerField(
        default=5,
        help_text="Note de 1 à 5"
    )
    ordre = models.PositiveIntegerField(default=0)
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Témoignage client"
        verbose_name_plural = "Témoignages clients"

    def __str__(self):
        return f"{self.nom} - {self.poste}"


class MembreEquipe(models.Model):
    """Membres de l'équipe dirigeante"""
    
    POLES_CHOICES = [
        ('groupe', 'Groupe OLOUSTREAM'),
        ('oloustream', 'OLOUSTREAM'),
        ('lagazelle', 'LA GAZELLE'),
        ('wadjotv', 'WADJO TV'),
        ('sentrio', 'SENTRIO'),
        ('expertia', 'EXPERTIA ACADEMY'),
    ]
    
    nom = models.CharField(max_length=200)
    poste = models.CharField(max_length=200)
    pole = models.CharField(
        max_length=50,
        choices=POLES_CHOICES,
        default='groupe'
    )
    photo = models.ImageField(
        upload_to='equipe/',
        blank=True,
        null=True
    )
    bio = models.TextField(blank=True)
    linkedin = models.URLField(blank=True, null=True)
    ordre = models.PositiveIntegerField(default=0)
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ['ordre']
        verbose_name = "Membre de l'équipe"
        verbose_name_plural = "Équipe"

    def __str__(self):
        return f"{self.nom} - {self.poste}"


class InformationGroupe(models.Model):
    """Informations générales du groupe (singleton)"""
    
    nom = models.CharField(max_length=200, default="Groupe OLOUSTREAM")
    slogan = models.CharField(
        max_length=300,
        default="Créer. Produire. Connecter. Sécuriser. Transmettre."
    )
    description_courte = models.TextField(
        help_text="Description courte affichée en page d'accueil"
    )
    description_longue = RichTextField(
        help_text="Description longue pour la page Groupe"
    )
    histoire = RichTextField(blank=True)
    vision = models.TextField(blank=True)
    mission = models.TextField(blank=True)
    valeurs = RichTextField(blank=True)
    ambition = models.TextField(blank=True)
    
    # Contact
    adresse = models.CharField(max_length=300)
    telephone = models.CharField(max_length=50)
    whatsapp = models.CharField(max_length=50)
    email = models.EmailField()
    
    # Horaires
    horaires = models.TextField(
        default="Lundi - Vendredi : 08h00 - 18h00\nSamedi : 09h00 - 13h00"
    )
    
    # Coordonnées GPS pour Google Maps
    latitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        blank=True,
        null=True
    )
    longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        blank=True,
        null=True
    )
    
    # Réseaux sociaux
    facebook = models.URLField(blank=True)
    youtube = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    tiktok = models.URLField(blank=True)
    
    # Logo et images
    logo = models.ImageField(
        upload_to='groupe/',
        blank=True,
        null=True
    )
    logo_blanc = models.ImageField(
        upload_to='groupe/',
        blank=True,
        null=True,
        help_text="Logo version blanche pour fonds sombres"
    )
    
    # SEO
    meta_description = models.CharField(
        max_length=160,
        blank=True
    )
    
    class Meta:
        verbose_name = "Information Groupe"
        verbose_name_plural = "Informations Groupe"

    def __str__(self):
        return self.nom
    
    def save(self, *args, **kwargs):
        # S'assurer qu'il n'y a qu'une seule instance (singleton)
        self.pk = 1
        super().save(*args, **kwargs)
    
    @classmethod
    def get_instance(cls):
        obj, created = cls.objects.get_or_create(pk=1, defaults={
            'nom': 'Groupe OLOUSTREAM',
            'description_courte': 'Un écosystème africain de solutions audiovisuelles, digitales, sécuritaires, médiatiques et de formation.',
            'description_longue': 'Le Groupe OLOUSTREAM est un écosystème intégré...',
            'adresse': 'Abidjan, Côte d\'Ivoire',
            'telephone': '+225 XX XX XX XX XX',
            'whatsapp': '+225XXXXXXXXXX',
            'email': 'contact@groupeoloustream.com',
        })
        return obj