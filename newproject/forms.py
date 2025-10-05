from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Course, Enrollment

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=[
        ('student', 'Student'),
        ('instructor', 'Instructor'),
    ])
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'role']

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'duration', 'fee', 'category', 'image']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }

class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ['status']