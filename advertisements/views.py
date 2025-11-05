from rest_framework import permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from advertisements.models import Advertisement, Favorite
from advertisements.permissions import IsOwnerOrAdmin
from advertisements.serializers import AdvertisementSerializer
from advertisements.filters import AdvertisementFilter


class AdvertisementViewSet(ModelViewSet):
    """ViewSet для объявлений."""

    queryset = Advertisement.objects.all()
    serializer_class = AdvertisementSerializer
    filterset_class = AdvertisementFilter

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_authenticated:
            return qs
        else:
            return qs.exclude(status='DRAFT')

    def get_permissions(self):
        """Получение прав для действий."""
        if self.action in ["create"]:
            return [permissions.IsAuthenticated()]
        elif self.action in ["update", "partial_update", "destroy"]:
            return [permissions.IsAuthenticated(), IsOwnerOrAdmin()]
        return []

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def add_to_favorites(self, request, pk=None):
        ad = self.get_object()
        if ad.creator == request.user:
            return Response({"error": "You cannot favorite your own advertisement."}, status=400)
        Favorite.objects.get_or_create(user=request.user, advertisement=ad)
        return Response({"message": "Added to favorites."})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def remove_from_favorites(self, request, pk=None):
        ad = self.get_object()
        Favorite.objects.filter(user=request.user, advertisement=ad).delete()
        return Response({"message": "Removed from favorites."})
