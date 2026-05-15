from django.db.models import Count, Q
from rest_framework import generics, status, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework.parsers import MultiPartParser, FormParser
from django_filters.rest_framework import DjangoFilterBackend

from .models import Employer, Candidate, Resume, JobListing, JobApplication, Notification
from .serializers import (
    RegisterSerializer, UserSerializer,
    EmployerSerializer, EmployerUpdateSerializer,
    CandidateSerializer, CandidateUpdateSerializer,
    ResumeSerializer,
    JobListingSerializer, JobListingCreateSerializer,
    JobApplicationSerializer, ApplicationCreateSerializer, ApplicationStatusUpdateSerializer,
    NotificationSerializer,
)
from .permissions import IsEmployer, IsCandidate, IsOwnerOrReadOnly, IsApplicationOwnerOrEmployer
from .filters import JobListingFilter




#  AUTH

class RegisterView(generics.CreateAPIView):
    """Register a new user as either 'employer' or 'candidate'."""
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {"message": "Registration successful.", "user_id": user.id},
            status=status.HTTP_201_CREATED
        )


class MeView(generics.RetrieveAPIView):
    """Return the logged-in user's info + role."""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        data = UserSerializer(request.user).data
        if hasattr(request.user, 'employer_profile'):
            data['role'] = 'employer'
            data['profile_id'] = request.user.employer_profile.id
        elif hasattr(request.user, 'candidate_profile'):
            data['role'] = 'candidate'
            data['profile_id'] = request.user.candidate_profile.id
        else:
            data['role'] = 'admin'
        return Response(data)




#  EMPLOYER

class EmployerListView(generics.ListAPIView):
    """Public list of all employers/companies."""
    queryset = Employer.objects.all()
    serializer_class = EmployerSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['company_name', 'industry', 'location']


class EmployerDetailView(generics.RetrieveAPIView):
    """Public employer profile."""
    queryset = Employer.objects.all()
    serializer_class = EmployerSerializer
    permission_classes = [AllowAny]


class EmployerUpdateView(generics.RetrieveUpdateAPIView):
    """Employer updates their own profile."""
    serializer_class = EmployerUpdateSerializer
    permission_classes = [IsAuthenticated, IsEmployer]

    def get_object(self):
        return self.request.user.employer_profile





#  CANDIDATE

class CandidateDetailView(generics.RetrieveAPIView):
    """Public candidate profile."""
    queryset = Candidate.objects.all()
    serializer_class = CandidateSerializer
    permission_classes = [AllowAny]


class CandidateUpdateView(generics.RetrieveUpdateAPIView):
    """Candidate updates their own profile."""
    serializer_class = CandidateUpdateSerializer
    permission_classes = [IsAuthenticated, IsCandidate]

    def get_object(self):
        return self.request.user.candidate_profile




#  RESUME

class ResumeListCreateView(generics.ListCreateAPIView):
    """List candidate's resumes / upload a new one."""
    serializer_class = ResumeSerializer
    permission_classes = [IsAuthenticated, IsCandidate]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        return Resume.objects.filter(candidate=self.request.user.candidate_profile)

    def perform_create(self, serializer):
        serializer.save(candidate=self.request.user.candidate_profile)


class ResumeDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get / update / delete a specific resume."""
    serializer_class = ResumeSerializer
    permission_classes = [IsAuthenticated, IsCandidate]

    def get_queryset(self):
        return Resume.objects.filter(candidate=self.request.user.candidate_profile)


class SetPrimaryResumeView(APIView):
    """Mark a resume as primary."""
    permission_classes = [IsAuthenticated, IsCandidate]

    def patch(self, request, pk):
        try:
            resume = Resume.objects.get(pk=pk, candidate=request.user.candidate_profile)
        except Resume.DoesNotExist:
            return Response({"error": "Resume not found."}, status=status.HTTP_404_NOT_FOUND)
        resume.is_primary = True
        resume.save()
        return Response({"message": "Primary resume updated."})




#  JOB LISTINGS

class JobListView(generics.ListAPIView):
    """
    Public job search with filters & full-text search.
    Filters: title, location, job_type, experience_level,
             salary_min, salary_max, skills, company, status
    Search:  ?search=keyword (searches title + description)
    Order:   ?ordering=-created_at (newest first, default)
    """
    queryset = JobListing.objects.filter(status='open').select_related('employer')
    serializer_class = JobListingSerializer
    permission_classes = [AllowAny]
    filterset_class = JobListingFilter
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description', 'skills_required', 'employer__company_name']
    ordering_fields = ['created_at', 'salary_min', 'salary_max', 'deadline']
    ordering = ['-created_at']


class JobDetailView(generics.RetrieveAPIView):
    """Public job detail."""
    queryset = JobListing.objects.all()
    serializer_class = JobListingSerializer
    permission_classes = [AllowAny]


class JobCreateView(generics.CreateAPIView):
    """Employer posts a new job."""
    serializer_class = JobListingCreateSerializer
    permission_classes = [IsAuthenticated, IsEmployer]

    def perform_create(self, serializer):
        serializer.save(employer=self.request.user.employer_profile)


class JobUpdateView(generics.RetrieveUpdateDestroyAPIView):
    """Employer edits / closes / deletes their own job."""
    serializer_class = JobListingCreateSerializer
    permission_classes = [IsAuthenticated, IsEmployer]

    def get_queryset(self):
        return JobListing.objects.filter(employer=self.request.user.employer_profile)


class EmployerJobListView(generics.ListAPIView):
    """List all jobs posted by the authenticated employer."""
    serializer_class = JobListingSerializer
    permission_classes = [IsAuthenticated, IsEmployer]

    def get_queryset(self):
        return JobListing.objects.filter(employer=self.request.user.employer_profile)





#  APPLICATIONS

class ApplyForJobView(generics.CreateAPIView):
    """Candidate applies for a job."""
    serializer_class = ApplicationCreateSerializer
    permission_classes = [IsAuthenticated, IsCandidate]

    def perform_create(self, serializer):
        candidate = self.request.user.candidate_profile
        application = serializer.save(candidate=candidate)

        # Send notification to employer
        Notification.objects.create(
            employer=application.job.employer,
            application=application,
            message=(
                f"New application from {self.request.user.get_full_name() or self.request.user.username} "
                f"for '{application.job.title}'."
            )
        )

    def create(self, request, *args, **kwargs):
        # Check for duplicate application
        job_id = request.data.get('job')
        if JobApplication.objects.filter(
            job_id=job_id,
            candidate=request.user.candidate_profile
        ).exists():
            return Response(
                {"error": "You have already applied for this job."},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().create(request, *args, **kwargs)


class CandidateApplicationListView(generics.ListAPIView):
    """Candidate tracks all their applications."""
    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated, IsCandidate]

    def get_queryset(self):
        return JobApplication.objects.filter(
            candidate=self.request.user.candidate_profile
        ).select_related('job', 'job__employer', 'resume')


class CandidateApplicationDetailView(generics.RetrieveDestroyAPIView):
    """Candidate views or withdraws (deletes) a specific application."""
    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated, IsCandidate]

    def get_queryset(self):
        return JobApplication.objects.filter(candidate=self.request.user.candidate_profile)

    def destroy(self, request, *args, **kwargs):
        """Withdraw application (set status to withdrawn instead of deleting)."""
        application = self.get_object()
        application.status = 'withdrawn'
        application.save()
        return Response({"message": "Application withdrawn successfully."})


class EmployerApplicationListView(generics.ListAPIView):
    """Employer views all applications for a specific job."""
    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated, IsEmployer]

    def get_queryset(self):
        job_id = self.kwargs['job_id']
        return JobApplication.objects.filter(
            job__id=job_id,
            job__employer=self.request.user.employer_profile
        ).select_related('candidate', 'candidate__user', 'resume')


class ApplicationStatusUpdateView(generics.UpdateAPIView):
    """Employer updates the status of an application."""
    serializer_class = ApplicationStatusUpdateSerializer
    permission_classes = [IsAuthenticated, IsEmployer]
    http_method_names = ['patch']

    def get_queryset(self):
        return JobApplication.objects.filter(job__employer=self.request.user.employer_profile)

    def perform_update(self, serializer):
        serializer.save()





#  NOTIFICATIONS

class NotificationListView(generics.ListAPIView):
    """Employer's notifications (new applications, etc.)."""
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated, IsEmployer]

    def get_queryset(self):
        return Notification.objects.filter(employer=self.request.user.employer_profile)


class MarkNotificationReadView(APIView):
    """Mark a single notification as read."""
    permission_classes = [IsAuthenticated, IsEmployer]

    def patch(self, request, pk):
        try:
            notif = Notification.objects.get(pk=pk, employer=request.user.employer_profile)
        except Notification.DoesNotExist:
            return Response({"error": "Notification not found."}, status=status.HTTP_404_NOT_FOUND)
        notif.is_read = True
        notif.save()
        return Response({"message": "Notification marked as read."})


class MarkAllNotificationsReadView(APIView):
    """Mark all employer notifications as read."""
    permission_classes = [IsAuthenticated, IsEmployer]

    def patch(self, request):
        Notification.objects.filter(
            employer=request.user.employer_profile, is_read=False
        ).update(is_read=True)
        return Response({"message": "All notifications marked as read."})





#  REPORTING / STATS (Optional Admin Feature)

class AdminStatsView(APIView):
    """Admin-only dashboard: platform-wide statistics."""
    permission_classes = [IsAdminUser]

    def get(self, request):
        data = {
            "total_employers":    Employer.objects.count(),
            "total_candidates":   Candidate.objects.count(),
            "total_jobs":         JobListing.objects.count(),
            "open_jobs":          JobListing.objects.filter(status='open').count(),
            "total_applications": JobApplication.objects.count(),
            "applications_by_status": list(
                JobApplication.objects.values('status').annotate(count=Count('id'))
            ),
            "top_employers_by_jobs": list(
                Employer.objects.annotate(job_count=Count('job_listings'))
                .order_by('-job_count')
                .values('company_name', 'job_count')[:5]
            ),
        }
        return Response(data)


class EmployerStatsView(APIView):
    """Employer's own stats: jobs posted, total applicants, status breakdown."""
    permission_classes = [IsAuthenticated, IsEmployer]

    def get(self, request):
        employer = request.user.employer_profile
        jobs = JobListing.objects.filter(employer=employer)
        applications = JobApplication.objects.filter(job__employer=employer)

        data = {
            "total_jobs_posted": jobs.count(),
            "open_jobs":         jobs.filter(status='open').count(),
            "total_applications": applications.count(),
            "applications_by_status": list(
                applications.values('status').annotate(count=Count('id'))
            ),
            "jobs_with_most_applications": list(
                jobs.annotate(app_count=Count('applications'))
                .order_by('-app_count')
                .values('title', 'app_count')[:5]
            ),
        }
        return Response(data)