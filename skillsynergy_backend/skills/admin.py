from django.contrib import admin
from skillsynergy_backend.skills.models import Skill, SkillCategory, UserSkill, SkillTag, SkillRecommendation

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'total_users', 'trending_score', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'description']

@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'order']
    search_fields = ['name']

@admin.register(UserSkill)
class UserSkillAdmin(admin.ModelAdmin):
    list_display = ['user', 'skill', 'proficiency', 'is_offering', 'is_learning', 'is_verified']
    list_filter = ['is_offering', 'is_learning', 'proficiency', 'is_verified']

admin.site.register(SkillTag)
admin.site.register(SkillRecommendation)
