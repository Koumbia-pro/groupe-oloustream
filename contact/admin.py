from django.contrib import admin
from .models import MessageContact, DemandeDevis


@admin.register(MessageContact)
class MessageContactAdmin(admin.ModelAdmin):
    list_display = ['nom', 'email', 'objet', 'statut', 'created_at']
    list_editable = ['statut']
    list_filter = ['statut', 'objet', 'created_at']
    readonly_fields = ['nom', 'prenom', 'email', 'telephone',
                      'organisation', 'objet', 'sujet',
                      'message', 'ip_address', 'created_at']
    search_fields = ['nom', 'email', 'sujet']
    
    fieldsets = (
        ('Expéditeur', {
            'fields': ('nom', 'prenom', 'email', 'telephone', 'organisation')
        }),
        ('Message', {
            'fields': ('objet', 'sujet', 'message')
        }),
        ('Gestion', {
            'fields': ('statut', 'notes_internes')
        }),
        ('Métadonnées', {
            'fields': ('ip_address', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(DemandeDevis)
class DemandeDevisAdmin(admin.ModelAdmin):
    list_display = ['nom', 'email', 'service', 'statut', 'created_at']
    list_editable = ['statut']
    list_filter = ['statut', 'service']
    search_fields = ['nom', 'email']