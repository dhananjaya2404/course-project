from django.contrib import admin
from .models import User, Course, Transaction, Enrollment

class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'category', 'fee', 'status', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'description', 'instructor__username')
    readonly_fields = ('id', 'created_at')
    actions = ['approve_courses', 'reject_courses']
    
    def approve_courses(self, request, queryset):
        queryset.update(status='approved')
    approve_courses.short_description = "Approve selected courses"
    
    def reject_courses(self, request, queryset):
        queryset.update(status='rejected')
    reject_courses.short_description = "Reject selected courses"

class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'progress', 'enrolled_at')
    list_filter = ('progress',)
    search_fields = ('student__username', 'course__title')
    readonly_fields = ('id', 'enrolled_at')

class TransactionAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'user', 'course', 'amount', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('transaction_id', 'user__username', 'course__title')
    readonly_fields = ('id', 'created_at')

class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'email')
    readonly_fields = ('date_joined', 'last_login')

# Register models
admin.site.register(User, UserAdmin)
admin.site.register(Course, CourseAdmin)
admin.site.register(Transaction, TransactionAdmin)
admin.site.register(Enrollment, EnrollmentAdmin)