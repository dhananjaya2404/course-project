from django.shortcuts import render, redirect
from django.http import HttpResponse
from newproject.models import Course, User, Enrollment, Transaction

def home(request):
    return render(request, 'newproject/home.html', {})

def course_list(request):
    courses = Course.objects.filter(status='approved')
    
    # Filter by category
    category = request.GET.get('category')
    if category:
        courses = courses.filter(category=category)
    
    # Filter by price range
    min_fee = request.GET.get('min_fee')
    max_fee = request.GET.get('max_fee')
    if min_fee:
        courses = courses.filter(fee__gte=min_fee)
    if max_fee:
        courses = courses.filter(fee__lte=max_fee)
    
    # Search by title or description
    search_query = request.GET.get('search')
    if search_query:
        courses = courses.filter(title__icontains=search_query) | courses.filter(description__icontains=search_query)
    
    # Get all categories for filter dropdown
    categories = Course.objects.values_list('category', flat=True).distinct()
    
    # Handle filter saving
    if request.method == 'POST' and request.user.is_authenticated:
        from .models import Filter
        filter_name = request.POST.get('filter_name')
        if filter_name:
            # Save the filter
            Filter.objects.create(
                user=request.user,
                name=filter_name,
                category=category,
                min_fee=min_fee if min_fee else None,
                max_fee=max_fee if max_fee else None,
                min_duration=request.GET.get('min_duration'),
                max_duration=request.GET.get('max_duration')
            )
            return redirect('course_list')
    
    # Get saved filters for the user
    saved_filters = []
    if request.user.is_authenticated:
        from .models import Filter
        saved_filters = Filter.objects.filter(user=request.user)
        
        # Apply saved filter if requested
        filter_id = request.GET.get('filter_id')
        if filter_id:
            try:
                saved_filter = Filter.objects.get(id=filter_id, user=request.user)
                # Apply the saved filter parameters
                if saved_filter.category:
                    category = saved_filter.category
                    courses = courses.filter(category=category)
                if saved_filter.min_fee:
                    min_fee = saved_filter.min_fee
                    courses = courses.filter(fee__gte=min_fee)
                if saved_filter.max_fee:
                    max_fee = saved_filter.max_fee
                    courses = courses.filter(fee__lte=max_fee)
                if saved_filter.min_duration:
                    courses = courses.filter(duration__gte=saved_filter.min_duration)
                if saved_filter.max_duration:
                    courses = courses.filter(duration__lte=saved_filter.max_duration)
            except Filter.DoesNotExist:
                pass
    
    context = {
        'courses': courses,
        'categories': categories,
        'current_category': category,
        'search_query': search_query,
        'min_fee': min_fee,
        'max_fee': max_fee,
        'saved_filters': saved_filters
    }
    return render(request, 'newproject/course_list.html', context)

def course_detail(request, pk):
    try:
        course = Course.objects.get(pk=pk)
        # Check if user is enrolled
        is_enrolled = False
        if request.user.is_authenticated and request.user.role == 'student':
            is_enrolled = Enrollment.objects.filter(student=request.user, course=course).exists()
        
        context = {
            'course': course,
            'is_enrolled': is_enrolled,
            'is_instructor': request.user.is_authenticated and (request.user == course.instructor),
            'is_admin': request.user.is_authenticated and request.user.role == 'admin'
        }
        return render(request, 'newproject/course_detail.html', context)
    except Course.DoesNotExist:
        return HttpResponse("Course not found", status=404)

def register(request):
    return render(request, 'newproject/register.html', {})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        from django.contrib.auth import authenticate, login
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'newproject/login.html', {'error': 'Invalid credentials'})
    return render(request, 'newproject/login.html', {})

def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect('home')

def profile(request):
    return HttpResponse("Profile page")

def course_create(request):
    from .forms import CourseForm
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            course.save()
            return redirect('course_detail', pk=course.id)
    else:
        form = CourseForm()
    return render(request, 'newproject/course_form.html', {'form': form, 'title': 'Create Course'})

def course_update(request, pk):
    from .forms import CourseForm
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            return redirect('course_detail', pk=course.id)
    else:
        form = CourseForm(instance=course)
    return render(request, 'newproject/course_form.html', {'form': form, 'title': 'Update Course'})

def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        course.delete()
        return redirect('course_list')
    return render(request, 'newproject/course_confirm_delete.html', {'course': course})

def enroll_course(request, pk):
    return HttpResponse("Enroll course page")

def update_enrollment_status(request, pk):
    return HttpResponse("Update enrollment status")

def approve_course(request, pk):
    return HttpResponse("Approve course")

def reject_course(request, pk):
    return HttpResponse("Reject course")

def admin_dashboard(request):
    return HttpResponse("Admin dashboard")

def instructor_dashboard(request):
    return HttpResponse("Instructor dashboard")

def my_courses(request):
    return HttpResponse("My courses")