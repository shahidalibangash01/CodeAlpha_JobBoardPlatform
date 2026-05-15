from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Employer, Candidate, Resume, JobListing, JobApplication, Notification




#  AUTH / USER

class RegisterSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, min_length=6)
    role      = serializers.ChoiceField(choices=['employer', 'candidate'], write_only=True)

    class Meta:
        model  = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'password', 'role']

    def create(self, validated_data):
        role = validated_data.pop('role')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()

        # Auto-create profile based on role
        if role == 'employer':
            Employer.objects.create(user=user, company_name=f"{user.username}'s Company")
        else:
            Candidate.objects.create(user=user)

        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']




#  EMPLOYER

class EmployerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model  = Employer
        fields = '__all__'


class EmployerUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Employer
        exclude = ['user', 'created_at']




#  CANDIDATE

class CandidateSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model  = Candidate
        fields = '__all__'


class CandidateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Candidate
        exclude = ['user', 'created_at']




#  RESUME

class ResumeSerializer(serializers.ModelSerializer):
    candidate = serializers.StringRelatedField(read_only=True)

    class Meta:
        model  = Resume
        fields = '__all__'

    def validate_file(self, value):
        allowed_extensions = ['.pdf', '.doc', '.docx']
        import os
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in allowed_extensions:
            raise serializers.ValidationError("Only PDF, DOC, and DOCX files are allowed.")
        if value.size > 5 * 1024 * 1024:  # 5 MB limit
            raise serializers.ValidationError("File size must not exceed 5 MB.")
        return value




#  JOB LISTING

class JobListingSerializer(serializers.ModelSerializer):
    employer_name    = serializers.CharField(source='employer.company_name', read_only=True)
    employer_logo    = serializers.ImageField(source='employer.logo', read_only=True)
    application_count = serializers.SerializerMethodField()

    class Meta:
        model  = JobListing
        fields = '__all__'
        read_only_fields = ['employer', 'created_at', 'updated_at']

    def get_application_count(self, obj):
        return obj.applications.count()


class JobListingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = JobListing
        exclude = ['employer', 'created_at', 'updated_at']





#  JOB APPLICATION

class JobApplicationSerializer(serializers.ModelSerializer):
    candidate_name  = serializers.CharField(source='candidate.user.get_full_name', read_only=True)
    candidate_email = serializers.CharField(source='candidate.user.email', read_only=True)
    job_title       = serializers.CharField(source='job.title', read_only=True)
    company_name    = serializers.CharField(source='job.employer.company_name', read_only=True)
    resume_url      = serializers.SerializerMethodField()

    class Meta:
        model  = JobApplication
        fields = '__all__'
        read_only_fields = ['candidate', 'applied_at', 'updated_at']

    def get_resume_url(self, obj):
        if obj.resume and obj.resume.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.resume.file.url)
        return None


class ApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = JobApplication
        fields = ['job', 'resume', 'cover_letter']

    def validate_job(self, value):
        if value.status != 'open':
            raise serializers.ValidationError("This job listing is not currently accepting applications.")
        return value


class ApplicationStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = JobApplication
        fields = ['status', 'employer_note']





#  NOTIFICATION

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Notification
        fields = '__all__'
        read_only_fields = ['employer', 'application', 'message', 'created_at']