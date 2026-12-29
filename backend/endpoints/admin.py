from django.contrib import admin
from .models import Project, APIEndpoint, EndpointNote

admin.site.register(Project)
admin.site.register(APIEndpoint)
admin.site.register(EndpointNote)
