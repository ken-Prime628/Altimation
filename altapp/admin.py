from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Opportunity, Application, StudentProfile, EmployerProfile, JobseekerProfile

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Role', {'fields': ('role',)}),
    )

@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display = ('title', 'opportunity_type', 'employer', 'location', 'is_active', 'created_at')
    list_filter = ('opportunity_type', 'is_active')
    search_fields = ('title', 'tags', 'location')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('applicant', 'opportunity', 'status', 'applied_at')
    list_filter = ('status',)

admin.site.register(StudentProfile)
admin.site.register(EmployerProfile)
admin.site.register(JobseekerProfile)
