from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from skillsynergy_backend.users.models import User, UserSettings, UserConnection, UserAvailability

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['email', 'username', 'full_name', 'is_active', 'email_verified', 'created_at']
    list_filter = ['is_active', 'email_verified', 'identity_verified']
    search_fields = ['email', 'username', 'full_name']
    ordering = ['-created_at']
    fieldsets = UserAdmin.fieldsets + (
        ('Profile', {'fields': ('full_name', 'bio', 'avatar', 'location', 'timezone')}),
        ('Stats', {'fields': ('total_swaps', 'completed_swaps', 'rating_average', 'trust_score')}),
        ('Verification', {'fields': ('email_verified', 'phone_verified', 'identity_verified')}),
    )

admin.site.register(UserSettings)
admin.site.register(UserConnection)
admin.site.register(UserAvailability)
