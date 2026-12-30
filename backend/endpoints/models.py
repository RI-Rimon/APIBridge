from django.db import models
from django.contrib.auth.models import User


class Project(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=140, unique=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    created_at = models.DateTimeField(auto_now_add=True)
    members = models.ManyToManyField(User, related_name='member_projects', blank=True)
    
    def __str__(self):
        return self.name


class APIEndpoint(models.Model):
    METHOD_CHOICES = [
        ('GET', 'GET'),
        ('POST', 'POST'),
        ('PUT', 'PUT'),
        ('DELETE', 'DELETE'),
    ]

    STATUS_CHOICES = [
        ('planned', 'Planned'),
        ('building', 'Building'),
        ('ready', 'Ready'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='endpoints')
    title = models.CharField(max_length=150)
    method = models.CharField(max_length=10, choices=METHOD_CHOICES, default='GET')
    path = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    sample_response = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    has_breaking_change = models.BooleanField(default=False)
    breaking_change_warning = models.TextField(blank=True, default="")

    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['project', 'method', 'path'],
                name='unique_endpoint_per_project'
            )
        ]

    def __str__(self):
        return f"{self.method} {self.path} ({self.status})"

class EndpointNote(models.Model):
    endpoint = models.ForeignKey(APIEndpoint, on_delete=models.CASCADE, related_name= 'notes')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='endpoint_notes')
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
            return f"Note on {self.endpoint.path} by {self.author.username}"    