from django_filters import rest_framework as filters
from advertisements.models import Advertisement


class AdvertisementFilter(filters.FilterSet):
    """Фильтры для объявлений."""

    created_at = filters.DateFromToRangeFilter()

    favorites = filters.BooleanFilter(method='filter_favorites')

    class Meta:
        model = Advertisement
        fields = ['status', 'created_at']  #

    def filter_favorites(self, queryset, name, value):
        if value and self.request.user.is_authenticated:
            from .models import Favorite
            favorite_ids = Favorite.objects.filter(user=self.request.user).values_list('advertisement_id', flat=True)
            return queryset.filter(id__in=favorite_ids)
        return queryset
