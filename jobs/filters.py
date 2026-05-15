import django_filters
from .models import JobListing


class JobListingFilter(django_filters.FilterSet):
    """
    Supports filtering jobs by:
      - title (partial match)
      - location (partial match)
      - job_type (exact)
      - experience_level (exact)
      - salary_min / salary_max range
      - skills (partial match on skills_required field)
      - company (partial match on employer's company_name)
      - status (exact)
    """
    title           = django_filters.CharFilter(lookup_expr='icontains', label='Job Title')
    location        = django_filters.CharFilter(lookup_expr='icontains', label='Location')
    job_type        = django_filters.ChoiceFilter(choices=JobListing.JOB_TYPE_CHOICES)
    experience_level = django_filters.ChoiceFilter(choices=JobListing.EXPERIENCE_CHOICES)
    salary_min      = django_filters.NumberFilter(field_name='salary_min', lookup_expr='gte', label='Min Salary')
    salary_max      = django_filters.NumberFilter(field_name='salary_max', lookup_expr='lte', label='Max Salary')
    skills          = django_filters.CharFilter(field_name='skills_required', lookup_expr='icontains', label='Skills')
    company         = django_filters.CharFilter(field_name='employer__company_name', lookup_expr='icontains', label='Company')
    status          = django_filters.ChoiceFilter(choices=JobListing.STATUS_CHOICES)

    class Meta:
        model  = JobListing
        fields = ['title', 'location', 'job_type', 'experience_level',
                  'salary_min', 'salary_max', 'skills', 'company', 'status']