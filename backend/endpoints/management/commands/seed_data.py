from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from endpoints.models import APIEndpoint, EndpointNote, Project


class Command(BaseCommand):
    help = "Populate idempotent demo users, project, endpoints, and notes for APIBridge."

    def handle(self, *args, **options):
        demo_password = "demo1234"

        demo_backend, backend_created = User.objects.get_or_create(
            username="demo_backend",
            defaults={"email": "backend@apibridge.dev"},
        )
        if backend_created:
            demo_backend.set_password(demo_password)
            demo_backend.save()

        demo_frontend, frontend_created = User.objects.get_or_create(
            username="demo_frontend",
            defaults={"email": "frontend@apibridge.dev"},
        )
        if frontend_created:
            demo_frontend.set_password(demo_password)
            demo_frontend.save()

        project, _ = Project.objects.get_or_create(
            slug="e-commerce-app",
            defaults={
                "name": "E-Commerce App",
                "owner": demo_backend,
            },
        )
        project.members.add(demo_frontend)

        APIEndpoint.objects.get_or_create(
            project=project,
            method="GET",
            path="products/",
            defaults={
                "title": "List Products",
                "status": "ready",
                "sample_response": {
                    "count": 2,
                    "results": [
                        {
                            "id": 101,
                            "name": "Wireless Mechanical Keyboard",
                            "price": 129.99,
                            "stock": 42,
                            "category": {"id": 1, "name": "Peripherals"},
                        },
                        {
                            "id": 102,
                            "name": "USB-C Studio Hub",
                            "price": 79.50,
                            "stock": 18,
                            "category": {"id": 2, "name": "Accessories"},
                        },
                    ],
                },
            },
        )

        APIEndpoint.objects.get_or_create(
            project=project,
            method="POST",
            path="orders/",
            defaults={
                "title": "Create Order",
                "status": "building",
                "sample_response": {
                    "order_id": "ORD-2027-0084",
                    "status": "pending_payment",
                    "currency": "USD",
                    "total": 209.49,
                    "items": [
                        {"product_id": 101, "quantity": 1, "unit_price": 129.99},
                        {"product_id": 102, "quantity": 1, "unit_price": 79.50},
                    ],
                },
            },
        )

        profile_endpoint, _ = APIEndpoint.objects.get_or_create(
            project=project,
            method="GET",
            path="users/profile/",
            defaults={
                "title": "Get User Profile",
                "status": "planned",
                "sample_response": {
                    "user": {
                        "id": "usr_9f8a2c",
                        "username": "alex_mercer",
                        "email": "alex@example.com",
                    },
                    "address": {
                        "city": "Seattle",
                        "zip": "98101",
                    },
                },
                "has_breaking_change": True,
                "breaking_change_warning": (
                    "Removed field 'address.zip'; Type changed for 'user.id' (int -> str)"
                ),
            },
        )

        EndpointNote.objects.get_or_create(
            endpoint=profile_endpoint,
            author=demo_frontend,
            message=(
                "Can we keep address.zip in the response and confirm if user.id is switching from int to str?"
            ),
        )

        EndpointNote.objects.get_or_create(
            endpoint=profile_endpoint,
            author=demo_backend,
            message=(
                "user.id is migrating to a string ID in v2; we will keep address.zip aliased until the frontend updates."
            ),
        )

        self.stdout.write(self.style.SUCCESS("APIBridge demo data seeded successfully!"))
        self.stdout.write(f"  Project: {project.name} (slug: {project.slug})")
        self.stdout.write(f"  Endpoints: {project.endpoints.count()} | Notes: {EndpointNote.objects.filter(endpoint__project=project).count()}")
        self.stdout.write("  Demo login credentials:")
        self.stdout.write(f"    - Owner:  demo_backend  / {demo_password}")
        self.stdout.write(f"    - Member: demo_frontend / {demo_password}")
