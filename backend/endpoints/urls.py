from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProjectViewSet, APIEndpointViewSet, mock_endpoint_view, EndpointNoteViewSet

router = DefaultRouter()
router.register(r'projects', ProjectViewSet, basename='project')
router.register(r'endpoints', APIEndpointViewSet, basename='endpoint')
router.register(r'notes', EndpointNoteViewSet, basename='note')

urlpatterns = [
    path('api/', include(router.urls)),
    path('mock/<slug:project_slug>/<path:endpoint_path>', mock_endpoint_view, name='mock-endpoint'),

]