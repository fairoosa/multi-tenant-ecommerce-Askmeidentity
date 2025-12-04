from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Order
from .serializers import OrderSerializer
from accounts.permissions import IsOwnerOrStaff
from rest_framework.decorators import action

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]  # further restrictions in methods

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Order.objects.all()
        if user.role in ["owner", "staff"]:
            return Order.objects.filter(tenant=user.tenant)
        # customer: only their orders
        return Order.objects.filter(tenant=user.tenant, customer=user)

    def get_permissions(self):
        # create: customer allowed
        if self.action == "create":
            return [IsAuthenticated()]
        # partial update / update / destroy: owner or staff only
        if self.action in ["update", "partial_update", "destroy", "set_status"]:
            return [IsAuthenticated(), IsOwnerOrStaff()]
        # list/retrieve -> authenticated users; list filtered above
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save()  # create() handles tenant & customer

    # Optional custom action to set status (owner/staff)
    @action(detail=True, methods=["post"], url_path="set-status")
    def set_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get("status")
        if new_status not in dict(Order.STATUS_CHOICES):
            return Response({"detail": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)
        order.status = new_status
        order.save(update_fields=["status"])
        return Response({"detail": "Status updated", "status": order.status})
