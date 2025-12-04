from rest_framework import viewsets, filters, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Product
from .serializers import ProductSerializer
from accounts.permissions import IsOwnerOrStaff  # you created this
from django.shortcuts import get_object_or_404




class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'sku', 'description']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsOwnerOrStaff()]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Product.objects.none()
        qs = Product.objects.filter(tenant=user.tenant)
        if user.role == 'customer':
            qs = qs.filter(is_active=True)
        return qs

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.user.tenant)

    def perform_update(self, serializer):
        user = self.request.user
        if user.role == 'staff':
            obj = self.get_object()
            if obj.assigned_to_id != user.id:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("Staff can only modify products assigned to them.")
        serializer.save()

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return Response(
            {"message": "Product deleted successfully"},
            status=200
        )
