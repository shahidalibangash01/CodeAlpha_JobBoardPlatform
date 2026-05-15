from django.contrib import admin
from .models import Employer, Candidate, Resume, JobListing, JobApplication, Notification


@admin.register(Employer)
class EmployerAdmin(admin.ModelAdmin):
    list_display  = ['company_name', 'user', 'industry', 'location', 'created_at']
    search_fields = ['company_name', 'user__username', 'industry']
    list_filter   = ['industry', 'created_at']


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display  = ['user', 'location', 'experience_years', 'created_at']
    search_fields = ['user__username', 'user__email', 'skills']
    list_filter   = ['experience_years', 'created_at']


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display  = ['title', 'candidate', 'is_primary', 'uploaded_at']
    list_filter   = ['is_primary', 'uploaded_at']
    search_fields = ['title', 'candidate__user__username']


@admin.register(JobListing)
class JobListingAdmin(admin.ModelAdmin):
    list_display  = ['title', 'employer', 'job_type', 'experience_level', 'status', 'created_at', 'deadline']
    list_filter   = ['job_type', 'experience_level', 'status', 'created_at']
    search_fields = ['title', 'employer__company_name', 'location', 'skills_required']
    list_editable = ['status']


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display  = ['candidate', 'job', 'status', 'applied_at', 'updated_at']
    list_filter   = ['status', 'applied_at']
    search_fields = ['candidate__user__username', 'job__title']
    list_editable = ['status']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display  = ['employer', 'message', 'is_read', 'created_at']
    list_filter   = ['is_read', 'created_at']
    search_fields = ['employer__company_name', 'message']