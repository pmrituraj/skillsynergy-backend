from django.contrib import admin
from skillsynergy_backend.organizations.models import (
    Organization, OrganizationMember, OrganizationInvite,
    OrganizationSkill, OrganizationChallenge)

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ['name', 'org_type', 'member_count', 'is_active', 'is_public']
    list_filter = ['org_type', 'is_active', 'is_public']
    search_fields = ['name', 'slug']

@admin.register(OrganizationMember)
class OrganizationMemberAdmin(admin.ModelAdmin):
    list_display = ['user', 'organization', 'role', 'status', 'joined_at']
    list_filter = ['role', 'status']

admin.site.register(OrganizationInvite)
admin.site.register(OrganizationSkill)
admin.site.register(OrganizationChallenge)
