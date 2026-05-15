from django.urls import path
from . import views

urlpatterns = [

    #  Auth 
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/me/',       views.MeView.as_view(),       name='me'),

    #  Employers 
    path('employers/',              views.EmployerListView.as_view(),   name='employer-list'),
    path('employers/<int:pk>/',     views.EmployerDetailView.as_view(), name='employer-detail'),
    path('employers/profile/edit/', views.EmployerUpdateView.as_view(), name='employer-edit'),

    #  Candidates 
    path('candidates/<int:pk>/',     views.CandidateDetailView.as_view(), name='candidate-detail'),
    path('candidates/profile/edit/', views.CandidateUpdateView.as_view(), name='candidate-edit'),

    #  Resumes 
    path('resumes/',                         views.ResumeListCreateView.as_view(),  name='resume-list-create'),
    path('resumes/<int:pk>/',                views.ResumeDetailView.as_view(),      name='resume-detail'),
    path('resumes/<int:pk>/set-primary/',    views.SetPrimaryResumeView.as_view(),  name='resume-set-primary'),

    # Jobs 
    path('jobs/',                views.JobListView.as_view(),       name='job-list'),         # Public search
    path('jobs/<int:pk>/',       views.JobDetailView.as_view(),     name='job-detail'),       # Public detail
    path('jobs/post/',           views.JobCreateView.as_view(),     name='job-create'),       # Employer posts
    path('jobs/<int:pk>/edit/',  views.JobUpdateView.as_view(),     name='job-edit'),         # Employer edits
    path('jobs/my-listings/',    views.EmployerJobListView.as_view(), name='my-listings'),    # Employer's own

    #  Applications 
    path('jobs/apply/',                                   views.ApplyForJobView.as_view(),             name='apply'),
    path('applications/mine/',                            views.CandidateApplicationListView.as_view(),name='my-applications'),
    path('applications/<int:pk>/',                        views.CandidateApplicationDetailView.as_view(), name='application-detail'),
    path('jobs/<int:job_id>/applications/',               views.EmployerApplicationListView.as_view(), name='job-applications'),
    path('applications/<int:pk>/update-status/',          views.ApplicationStatusUpdateView.as_view(), name='application-status'),

    # Notifications 
    path('notifications/',                   views.NotificationListView.as_view(),       name='notifications'),
    path('notifications/<int:pk>/read/',     views.MarkNotificationReadView.as_view(),   name='notification-read'),
    path('notifications/read-all/',          views.MarkAllNotificationsReadView.as_view(), name='notifications-read-all'),

    #  Stats  
    path('stats/admin/',    views.AdminStatsView.as_view(),    name='admin-stats'),
    path('stats/employer/', views.EmployerStatsView.as_view(), name='employer-stats'),

]