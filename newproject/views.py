import logging
import uuid
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from .models import Course, Enrollment, Transaction
from .serializers import (
    CourseSerializer,
    EnrollmentSerializer,
    TransactionSerializer,
    UserSerializer,
)
from .permissions import IsAdmin, IsInstructor

logger = logging.getLogger(__name__)


# ===================== USER VIEWSET =====================

class UserViewSet(viewsets.ModelViewSet):
    queryset = get_user_model().objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]


# ===================== COURSE VIEWSET =====================

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all().order_by('-created_at')
    serializer_class = CourseSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsInstructor()]
        if self.action in ['approve', 'reject', 'reports']:
            return [IsAdmin()]
        return []

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)
        logger.info(f"Course created: {serializer.instance.title} by {self.request.user.username}")

    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def approve(self, request, pk=None):
        course = self.get_object()
        course.status = 'approved'
        course.save()
        logger.info(f"Course approved: {course.title} by {request.user.username}")
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def reject(self, request, pk=None):
        course = self.get_object()
        course.status = 'rejected'
        course.save()
        logger.info(f"Course rejected: {course.title} by {request.user.username}")
        return Response({'status': 'rejected'})

    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def reports(self, request):
        # simple analytics
        data = Course.objects.filter(status='approved').annotate(
            enrolled=Count('enrollments'),
            revenue=Sum('enrollments__transaction__amount')
        ).values('id', 'title', 'enrolled', 'revenue')
        return Response(list(data))


# ===================== ENROLLMENT VIEWSET =====================

class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer

    def create(self, request, *args, **kwargs):
        user = request.user
        course_id = request.data.get('course')

        # Ensure valid and approved course
        course = get_object_or_404(Course, id=course_id, status='approved')

        # Prevent duplicate enrollments
        if Enrollment.objects.filter(student=user, course=course).exists():
            return Response({'detail': 'Already enrolled in this course.'}, status=status.HTTP_400_BAD_REQUEST)

        # Simulate a transaction
        amount = course.fee
        transaction = Transaction.objects.create(
            transaction_id=str(uuid.uuid4()),
            user=user,
            amount=amount,
            status='success'
        )

        # Create enrollment record
        enrollment = Enrollment.objects.create(
            student=user,
            course=course,
            transaction=transaction
        )

        logger.info(f"User {user.username} enrolled in course {course.title}")

        serializer = self.get_serializer(enrollment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
