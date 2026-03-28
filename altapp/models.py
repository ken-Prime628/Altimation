from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('employer', 'Employer'),
        ('jobseeker', 'Job Seeker'),
        ('student', 'Student'),
        ('admin', 'Admin'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='jobseeker')

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

class Profile(models.fields.Field):
    pass # Generic base reference, we'll use separate profiles for simplicity

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    university = models.CharField(max_length=255, blank=True)
    major = models.CharField(max_length=255, blank=True)
    skills = models.TextField(blank=True, help_text="Comma separated skills")

class EmployerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employer_profile')
    company_name = models.CharField(max_length=255)
    company_website = models.URLField(blank=True)
    description = models.TextField(blank=True)

class JobseekerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='jobseeker_profile')
    experience_years = models.IntegerField(default=0)
    current_title = models.CharField(max_length=255, blank=True)
    skills = models.TextField(blank=True, help_text="Comma separated skills")

class Opportunity(models.Model):
    TYPE_CHOICES = (
        ('job', 'Full-Time Job'),
        ('internship', 'Internship'),
        ('scholarship', 'Scholarship'),
        ('freelance', 'Freelance/Gig')
    )
    employer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posted_opportunities')
    title = models.CharField(max_length=255)
    opportunity_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    location = models.CharField(max_length=255, help_text="City, State, or Remote")
    description = models.TextField()
    requirements = models.TextField()
    tags = models.CharField(max_length=255, help_text="Comma separated tags e.g. React, Python")
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class Application(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending Review'),
        ('reviewed', 'Under Review'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected')
    )
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)
    cover_letter = models.TextField(blank=True)

    def __str__(self):
        return f"{self.applicant.username} -> {self.opportunity.title}"
