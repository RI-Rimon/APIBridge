from django.db.models import Q
from rest_framework import viewsets, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import Project, APIEndpoint, EndpointNote
from .serializers import ProjectSerializer, APIEndpointSerializer, EndpointNoteSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer

    def get_queryset(self):
        user = self.request.user
        return Project.objects.filter(Q(owner=user) | Q(members=user)).distinct()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class APIEndpointViewSet(viewsets.ModelViewSet):
    serializer_class = APIEndpointSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'path', 'method']

    def get_queryset(self):
        user = self.request.user
        queryset = APIEndpoint.objects.filter(
            Q(project__owner=user) | Q(project__members=user)
        ).distinct()
        endpoint_status = self.request.query_params.get('status')
        if endpoint_status:
            queryset = queryset.filter(status=endpoint_status)
        return queryset


@api_view(['GET', 'POST', 'PUT', 'DELETE'])
@permission_classes([AllowAny])
def mock_endpoint_view(request, project_slug, endpoint_path):
    clean_path = endpoint_path.strip('/')
    endpoint = APIEndpoint.objects.filter(
        project__slug=project_slug,
        method=request.method,
        path__in=[clean_path, f"{clean_path}/", f"/{clean_path}/", f"/{clean_path}"]
    ).first()

    if not endpoint:
        return Response(
            {"error": f"No mock endpoint found for {request.method} /{clean_path}/ in project '{project_slug}'"},
            status=status.HTTP_404_NOT_FOUND
        )

    return Response(endpoint.sample_response)


class EndpointNoteViewSet(viewsets.ModelViewSet):
    serializer_class = EndpointNoteSerializer

    def get_queryset(self):
        user = self.request.user
        return EndpointNote.objects.filter(
            Q(endpoint__project__owner=user) | Q(endpoint__project__members=user)
        ).distinct()

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)