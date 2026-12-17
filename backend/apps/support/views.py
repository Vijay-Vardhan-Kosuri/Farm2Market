from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import SupportTicket, TicketMessage


class TicketMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.full_name', read_only=True)

    class Meta:
        model = TicketMessage
        fields = ['id', 'sender', 'sender_name', 'message', 'created_at']
        read_only_fields = ['sender']


class SupportTicketSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    messages = TicketMessageSerializer(many=True, read_only=True)

    class Meta:
        model = SupportTicket
        fields = [
            'id', 'ticket_number', 'user', 'user_name', 'assigned_to',
            'subject', 'category', 'priority', 'status', 'description',
            'messages', 'created_at',
        ]
        read_only_fields = ['ticket_number', 'user']


class SupportTicketViewSet(viewsets.ModelViewSet):
    serializer_class = SupportTicketSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status', 'priority', 'category']

    def get_queryset(self):
        user = self.request.user
        if user.has_role('CUSTOMER_SUPPORT') or user.has_role('PLATFORM_ADMIN') or user.has_role('SUPER_ADMIN'):
            return SupportTicket.objects.select_related('user').prefetch_related('messages').all()
        return SupportTicket.objects.select_related('user').prefetch_related('messages').filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def reply(self, request, pk=None):
        ticket = self.get_object()
        msg = TicketMessage.objects.create(
            ticket=ticket,
            sender=request.user,
            message=request.data.get('message', ''),
        )
        return Response(TicketMessageSerializer(msg).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def escalate(self, request, pk=None):
        ticket = self.get_object()
        ticket.status = SupportTicket.Status.ESCALATED
        ticket.priority = SupportTicket.Priority.URGENT
        ticket.save(update_fields=['status', 'priority', 'updated_at'])
        return Response(SupportTicketSerializer(ticket).data)
