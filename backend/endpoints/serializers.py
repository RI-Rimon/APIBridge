from rest_framework import serializers
from .models import Project, APIEndpoint, EndpointNote


def find_breaking_changes(old_data, new_data, prefix=""):
    changes = []
    if isinstance(old_data, dict) and isinstance(new_data, dict):
        for key, old_val in old_data.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if key not in new_data:
                changes.append(f"Removed field '{full_key}'")
            else:
                new_val = new_data[key]
                if type(old_val) is not type(new_val):
                    changes.append(
                        f"Type changed for '{full_key}' ({type(old_val).__name__} -> {type(new_val).__name__})"
                    )
                elif isinstance(old_val, dict):
                    changes.extend(find_breaking_changes(old_val, new_val, full_key))
    elif type(old_data) is not type(new_data):
        target = prefix or "root"
        changes.append(f"Type changed for '{target}' ({type(old_data).__name__} -> {type(new_data).__name__})")
    return changes


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['id', 'name', 'slug', 'owner', 'members', 'created_at']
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

        if 'sample_response' in validated_data:
            changes = find_breaking_changes(old_response, new_response)
            if changes:
                instance.has_breaking_change = True
                instance.breaking_change_warning = "; ".join(changes)
            else:
                instance.has_breaking_change = False
                instance.breaking_change_warning = ""

        return super().update(instance, validated_data)

    def validate_project(self, value):
        request = self.context.get('request')
        user = request.user if request else None
        if user and value.owner != user and not value.members.filter(id=user.id).exists():
            raise serializers.ValidationError("You do not have access to this project.")
        return value


class EndpointNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = EndpointNote
        fields = '__all__'
        read_only_fields = ['author']

    def validate_endpoint(self, value):
        request = self.context.get('request')
        user = request.user if request else None
        project = value.project
        if user and project.owner != user and not project.members.filter(id=user.id).exists():
            raise serializers.ValidationError("You do not have access to this endpoint.")
        return value