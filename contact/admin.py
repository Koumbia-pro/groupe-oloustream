from django.contrib import admin

from .models import DemandeDevis, MessageContact


@admin.register(MessageContact)
class MessageContactAdmin(admin.ModelAdmin):
    list_display = ['nom_complet', 'email', 'objet', 'organisation', 'statut', 'created_at']
    list_editable = ['statut']
    list_filter = ['statut', 'objet', 'created_at']
    search_fields = ['nom', 'prenom', 'email', 'organisation', 'sujet', 'message']
    date_hierarchy = 'created_at'
    readonly_fields = ['nom', 'prenom', 'email', 'telephone', 'organisation', 'objet',
                       'sujet', 'message', 'consentement', 'ip_address', 'created_at',
                       'updated_at']
    actions = ['marquer_lu', 'marquer_traite', 'archiver']
    fieldsets = (
        ('Expéditeur', {
            'fields': ('nom', 'prenom', 'email', 'telephone', 'organisation')
        }),
        ('Message', {
            'fields': ('objet', 'sujet', 'message', 'consentement')
        }),
        ('Suivi', {
            'fields': ('statut', 'notes_internes')
        }),
        ('Métadonnées', {
            'fields': ('ip_address', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def has_add_permission(self, request):
        return False  # les messages proviennent uniquement du site

    @admin.display(description='Nom', ordering='nom')
    def nom_complet(self, obj):
        return obj.get_nom_complet()

    @admin.action(description='Marquer comme lu')
    def marquer_lu(self, request, queryset):
        queryset.filter(statut='nouveau').update(statut='lu')

    @admin.action(description='Marquer comme traité')
    def marquer_traite(self, request, queryset):
        queryset.update(statut='traite')

    @admin.action(description='Archiver')
    def archiver(self, request, queryset):
        queryset.update(statut='archive')


@admin.register(DemandeDevis)
class DemandeDevisAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prenom', 'organisation', 'service', 'budget',
                    'date_souhaitee', 'statut', 'created_at']
    list_editable = ['statut']
    list_filter = ['statut', 'service', 'budget', 'created_at']
    search_fields = ['nom', 'prenom', 'email', 'organisation', 'description_projet']
    date_hierarchy = 'created_at'
    readonly_fields = ['nom', 'prenom', 'email', 'telephone', 'organisation', 'service',
                       'description_projet', 'date_souhaitee', 'lieu', 'budget',
                       'created_at', 'updated_at']
    fieldsets = (
        ('Demandeur', {
            'fields': ('nom', 'prenom', 'email', 'telephone', 'organisation')
        }),
        ('Projet', {
            'fields': ('service', 'description_projet', 'date_souhaitee', 'lieu', 'budget')
        }),
        ('Suivi', {
            'fields': ('statut', 'created_at', 'updated_at')
        }),
    )

    def has_add_permission(self, request):
        return False
