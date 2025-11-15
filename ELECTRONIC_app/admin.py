from django.contrib import admin
from .models import Profil, Publication, ContactMessage, ActivityLog, Service, MediaFile

class MediaFileInline(admin.TabularInline):
    model = MediaFile
    extra = 1
    fields = ('file', 'media_type', 'caption', 'is_featured')

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'service_type', 'is_active', 'created_at')
    list_filter = ('service_type', 'is_active')
    search_fields = ('title', 'description', 'content')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [MediaFileInline]

@admin.register(MediaFile)
class MediaFileAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'service', 'media_type', 'is_featured', 'created_at')
    list_filter = ('media_type', 'is_featured')
    search_fields = ('service__title', 'caption')

admin.site.register(Profil)
admin.site.register(Publication)
admin.site.register(ContactMessage)
admin.site.register(ActivityLog)
