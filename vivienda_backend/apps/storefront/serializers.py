import hashlib

from rest_framework import serializers

from apps.projects.models import Project


def _placeholder_image(seed: str, width: int = 1200, height: int = 800) -> str:
    """Deterministic placeholder cover image (no real project photography
    was provided in the catalog). Swap for real asset URLs once available —
    the frontend never needs to change, it always reads `cover_image` from
    this API."""
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16]
    return f"https://picsum.photos/seed/{digest}/{width}/{height}"


class PublicProjectListSerializer(serializers.ModelSerializer):
    cover_image = serializers.SerializerMethodField()
    has_brochure = serializers.SerializerMethodField()
    has_virtual_tour = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            "id",
            "slug",
            "name",
            "status",
            "city",
            "department",
            "locality_or_municipality",
            "min_price",
            "max_price",
            "available_units",
            "cover_image",
            "has_brochure",
            "has_virtual_tour",
        ]

    def get_cover_image(self, obj):
        return _placeholder_image(obj.slug)

    def get_has_brochure(self, obj):
        return bool(obj.brochure_url)

    def get_has_virtual_tour(self, obj):
        return bool(obj.virtual_tour_url)


class PublicProjectDetailSerializer(serializers.ModelSerializer):
    cover_image = serializers.SerializerMethodField()
    gallery = serializers.SerializerMethodField()
    virtual_tour_urls = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            "id",
            "slug",
            "name",
            "status",
            "city",
            "department",
            "locality_or_municipality",
            "latitude",
            "longitude",
            "min_price",
            "max_price",
            "available_units",
            "brochure_url",
            "virtual_tour_url",
            "virtual_tour_urls",
            "description",
            "amenities",
            "cover_image",
            "gallery",
        ]

    def get_cover_image(self, obj):
        return _placeholder_image(obj.slug)

    def get_gallery(self, obj):
        return [_placeholder_image(f"{obj.slug}-{i}") for i in range(1, 6)]

    def get_virtual_tour_urls(self, obj):
        return (obj.metadata or {}).get("virtual_tour_urls", [])


class ChatStartRequestSerializer(serializers.Serializer):
    project_slug = serializers.SlugField(required=False, allow_null=True, allow_blank=True)
    utm_source = serializers.CharField(required=False, allow_blank=True, default="")
    utm_medium = serializers.CharField(required=False, allow_blank=True, default="")
    utm_campaign = serializers.CharField(required=False, allow_blank=True, default="")
    landing_page = serializers.CharField(required=False, allow_blank=True, default="")
    referrer = serializers.CharField(required=False, allow_blank=True, default="")


class ChatMessageRequestSerializer(serializers.Serializer):
    conversation_id = serializers.UUIDField()
    message = serializers.CharField(max_length=4000, allow_blank=False)
