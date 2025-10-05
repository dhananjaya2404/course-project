from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from .views import CourseViewSet, UserViewSet
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import template_views

# Create a router for API endpoints
router = DefaultRouter()
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Template routes
    path('', template_views.home, name='home'),
    path('courses/', template_views.course_list, name='course_list'),
    path('courses/<int:pk>/', template_views.course_detail, name='course_detail'),
    path('courses/create/', template_views.course_create, name='course_create'),
    path('courses/<int:pk>/update/', template_views.course_update, name='course_update'),
    path('courses/<int:pk>/delete/', template_views.course_delete, name='course_delete'),
    path('courses/<int:pk>/enroll/', template_views.enroll_course, name='enroll_course'),
    path('enrollment/<int:pk>/update-status/', template_views.update_enrollment_status, name='update_enrollment_status'),
    path('courses/<int:pk>/approve/', template_views.approve_course, name='approve_course'),
    path('courses/<int:pk>/reject/', template_views.reject_course, name='reject_course'),
    path('dashboard/admin/', template_views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/instructor/', template_views.instructor_dashboard, name='instructor_dashboard'),
    path('my-courses/', template_views.my_courses, name='my_courses'),
    path('register/', template_views.register, name='register'),
    path('login/', template_views.login_view, name='login'),
    path('logout/', template_views.logout_view, name='logout'),
    path('profile/', template_views.profile, name='profile'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

