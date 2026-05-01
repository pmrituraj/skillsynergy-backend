from django.contrib import admin
from skillsynergy_backend.swaps.models import Swap, SwapProof, SwapFeedback, SwapSchedule, QuickHelpRequest

@admin.register(Swap)
class SwapAdmin(admin.ModelAdmin):
    list_display = ['initiator', 'receiver', 'initiator_skill', 'receiver_skill', 'status', 'created_at']
    list_filter = ['status', 'format', 'location_type']
    search_fields = ['initiator__email', 'receiver__email']

@admin.register(SwapFeedback)
class SwapFeedbackAdmin(admin.ModelAdmin):
    list_display = ['reviewer', 'reviewee', 'overall_rating', 'created_at']
    list_filter = ['overall_rating']

admin.site.register(SwapProof)
admin.site.register(SwapSchedule)
admin.site.register(QuickHelpRequest)
