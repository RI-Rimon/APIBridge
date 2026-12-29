from rest_framework import serializers
from .models import Project, APIEndpoint, EndpointNote


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['id', 'name', 'slug', 'owner', 'created_at']
        read_only_fields = ['owner']


class APIEndpointSerializer(serializers.ModelSerializer):
    mock_url = serializers.SerializerMethodField()

    class Meta:
        model = APIEndpoint
        fields = [
            'id',
            'project',
            'title',
            'method',
            'path',
            'status',
            'sample_response',
            'updated_at',
            'mock_url',
            'has_breaking_change',
            'breaking_change_warning',
        ]
        read_only_fields = ['has_breaking_change', 'breaking_change_warning']

    def get_mock_url(self, obj):
        request = self.context.get('request')
        path = obj.path.strip('/')
        url = f"/mock/{obj.project.slug}/{path}/"
        if request:
            return request.build_absolute_uri(url)
        return url

    def update(self, instance, validated_data):
        old_response = instance.sample_response
        new_response = validated_data.get('sample_response', old_response)

        if isinstance(old_response, dict) and isinstance(new_response, dict):
            removed_keys = set(old_response.keys()) - set(new_response.keys())
            if removed_keys:
                instance.has_breaking_change = True
                instance.breaking_change_warning = f"Removed fields: {', '.join(removed_keys)}"
            else:
                instance.has_breaking_change = False
                instance.breaking_change_warning = ""

        return super().update(instance, validated_data)


    
class EndpointNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = EndpointNote
        fields = '__all__'
        read_only_fields = ['author']


        