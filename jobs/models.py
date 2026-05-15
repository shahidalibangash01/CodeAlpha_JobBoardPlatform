from django.db import models
from django.contrib.auth.models import User



#  EMPLOYER

class Employer(models.Model):
    user        = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employer_profile')
    company_name = models.CharField(max_length=255)
    company_website = models.URLField(blank=True, null=True)
    industry    = models.CharField(max_length=100, blank=True)
    location    = models.CharField(max_length=150, blank=True)
    description = models.TextField(blank=True)
    logo        = models.ImageField(upload_to='employer_logos/', blank=True, null=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name


 
 
#  CANDIDATE

class Candidate(models.Model):
    user        = models.OneToOneField(User, on_delete=models.CASCADE, related_name='candidate_profile')
    phone       = models.CharField(max_length=20, blank=True)
    location    = models.CharField(max_length=150, blank=True)
    bio         = models.TextField(blank=True)
    skills      = models.TextField(blank=True, help_text='Comma-separated skills')
    experience_years = models.PositiveIntegerField(default=0)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.user.username})"




#  RESUME

class Resume(models.Model):
    candidate   = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='resumes')
    title       = models.CharField(max_length=200, help_text='e.g. "Backend Dev Resume 2024"')
    file        = models.FileField(upload_to='resumes/')
    is_primary  = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Only one resume can be primary per candidate
        if self.is_primary:
            Resume.objects.filter(candidate=self.candidate, is_primary=True).update(is_primary=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} – {self.candidate}"




#  JOB LISTING

class JobListing(models.Model):
    JOB_TYPE_CHOICES = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('remote', 'Remote'),
    ]
    EXPERIENCE_CHOICES = [
        ('entry', 'Entry Level'),
        ('mid', 'Mid Level'),
        ('senior', 'Senior Level'),
        ('lead', 'Lead / Manager'),
    ]
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('closed', 'Closed'),
        ('paused', 'Paused'),
    ]

    employer        = models.ForeignKey(Employer, on_delete=models.CASCADE, related_name='job_listings')
    title           = models.CharField(max_length=255)
    description     = models.TextField()
    requirements    = models.TextField(blank=True)
    location        = models.CharField(max_length=150)
    job_type        = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='full_time')
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='entry')
    salary_min      = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    salary_max      = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    skills_required = models.TextField(blank=True, help_text='Comma-separated skills')
    status          = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
    deadline        = models.DateField(null=True, blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} @ {self.employer.company_name}"




#  JOB APPLICATION

class JobApplication(models.Model):
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('reviewing', 'Under Review'),
        ('shortlisted', 'Shortlisted'),
        ('interview', 'Interview Scheduled'),
        ('offered', 'Offer Extended'),
        ('rejected', 'Rejected'),
        ('withdrawn', 'Withdrawn'),
    ]

    job         = models.ForeignKey(JobListing, on_delete=models.CASCADE, related_name='applications')
    candidate   = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='applications')
    resume      = models.ForeignKey(Resume, on_delete=models.SET_NULL, null=True, blank=True)
    cover_letter = models.TextField(blank=True)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    employer_note = models.TextField(blank=True, help_text='Private note from employer')
    applied_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('job', 'candidate')  # One application per job per candidate
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.candidate} → {self.job.title} [{self.status}]"




#  EMPLOYER NOTIFICATION

class Notification(models.Model):
    employer    = models.ForeignKey(Employer, on_delete=models.CASCADE, related_name='notifications')
    application = models.ForeignKey(JobApplication, on_delete=models.CASCADE, null=True, blank=True)
    message     = models.CharField(max_length=500)
    is_read     = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.employer.company_name}: {self.message[:50]}"