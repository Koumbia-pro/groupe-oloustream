from django.db import models


class MessageContact(models.Model):
    """Messages reçus via le formulaire de contact"""
    
    OBJET_CHOICES = [
        ('audiovisuel', 'Production audiovisuelle / Live streaming'),
        ('podcast', 'Studio podcast'),
        ('digital', 'Communication digitale'),
        ('ereputation', 'E-réputation / Branding'),
        ('wadjo', 'Wadjo TV / Média / Partenariat'),
        ('securite', 'Sécurité intelligente'),
        ('formation', 'Formation'),
        ('devis', 'Demande de devis'),
        ('partenariat', 'Partenariat'),
        ('autre', 'Autre'),
    ]
    
    STATUT_CHOICES = [
        ('nouveau', 'Nouveau'),
        ('lu', 'Lu'),
        ('en_cours', 'En cours de traitement'),
        ('traite', 'Traité'),
        ('archive', 'Archivé'),
    ]
    
    # Informations de l'expéditeur
    nom = models.CharField(max_length=200)
    prenom = models.CharField(max_length=200, blank=True)
    email = models.EmailField()
    telephone = models.CharField(max_length=50, blank=True)
    organisation = models.CharField(
        max_length=200,
        blank=True,
        help_text="Entreprise, ONG, Institution..."
    )
    
    # Message
    objet = models.CharField(
        max_length=50,
        choices=OBJET_CHOICES,
        default='autre'
    )
    sujet = models.CharField(max_length=300)
    message = models.TextField()
    
    # Consentement RGPD
    consentement = models.BooleanField(
        default=False,
        help_text="J'accepte que mes données soient traitées"
    )
    
    # Gestion interne
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='nouveau'
    )
    notes_internes = models.TextField(
        blank=True,
        help_text="Notes pour l'équipe (non visible par le client)"
    )
    
    # Métadonnées
    ip_address = models.GenericIPAddressField(
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Message de contact"
        verbose_name_plural = "Messages de contact"

    def __str__(self):
        return f"{self.nom} - {self.get_objet_display()} - {self.created_at.strftime('%d/%m/%Y')}"
    
    def get_nom_complet(self):
        return f"{self.prenom} {self.nom}".strip()


class DemandeDevis(models.Model):
    """Demandes de devis spécifiques"""
    
    SERVICE_CHOICES = [
        ('captation', 'Captation multicaméras'),
        ('streaming', 'Live streaming professionnel'),
        ('podcast', 'Studio podcast vidéo'),
        ('documentaire', 'Production documentaire'),
        ('reportage', 'Reportage événementiel'),
        ('postproduction', 'Postproduction'),
        ('regie', 'Régie vidéo'),
        ('ecran_led', 'Location écrans LED'),
        ('visioconference', 'Visioconférence professionnelle'),
        ('photo', 'Photo corporate'),
        ('digital', 'Communication digitale'),
        ('social_media', 'Social Media Management'),
        ('branding', 'Branding'),
        ('securite', 'Sécurité intelligente'),
        ('formation_digital', 'Formation digital'),
        ('formation_audio', 'Formation audiovisuel'),
        ('autre', 'Autre'),
    ]
    
    BUDGET_CHOICES = [
        ('moins_500k', 'Moins de 500 000 FCFA'),
        ('500k_1m', '500 000 - 1 000 000 FCFA'),
        ('1m_5m', '1 000 000 - 5 000 000 FCFA'),
        ('plus_5m', 'Plus de 5 000 000 FCFA'),
        ('a_definir', 'Budget à définir'),
    ]
    
    # Contact
    nom = models.CharField(max_length=200)
    prenom = models.CharField(max_length=200, blank=True)
    email = models.EmailField()
    telephone = models.CharField(max_length=50)
    organisation = models.CharField(max_length=200, blank=True)
    
    # Projet
    service = models.CharField(
        max_length=50,
        choices=SERVICE_CHOICES
    )
    description_projet = models.TextField(
        help_text="Décrivez votre projet en détail"
    )
    date_souhaitee = models.DateField(
        blank=True,
        null=True,
        help_text="Date souhaitée pour la prestation"
    )
    lieu = models.CharField(
        max_length=200,
        blank=True,
        help_text="Lieu de la prestation"
    )
    budget = models.CharField(
        max_length=20,
        choices=BUDGET_CHOICES,
        default='a_definir'
    )
    
    # Gestion
    statut = models.CharField(
        max_length=20,
        default='nouveau',
        choices=[
            ('nouveau', 'Nouveau'),
            ('en_cours', 'En cours'),
            ('devis_envoye', 'Devis envoyé'),
            ('accepte', 'Accepté'),
            ('refuse', 'Refusé'),
            ('archive', 'Archivé'),
        ]
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Demande de devis"
        verbose_name_plural = "Demandes de devis"

    def __str__(self):
        return f"{self.nom} - {self.get_service_display()}"