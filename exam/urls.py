from django.urls import path
from django.contrib.auth import views as auth_views
from .views import (
    subject_list,
    start_exam,
    result_view,
    teacher_dashboard,
    review_exam,  # Make sure this view is imported
)

app_name = 'exam'  # important for namespacing URLs in templates

urlpatterns = [
    # =====================
    # Authentication URLs
    # =====================
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='registration/login.html'),
        name='login'
    ),
    path(
        'logout/',
        auth_views.LogoutView.as_view(next_page='exam:login'),
        name='logout'
    ),
    path(
        'password_reset/',
        auth_views.PasswordResetView.as_view(
            template_name='registration/password_reset.html'
        ),
        name='password_reset'
    ),
    path(
        'password_reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='registration/password_reset_done.html'
        ),
        name='password_reset_done'
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='registration/password_reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='registration/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

    # =====================
    # CBT Exam URLs
    # =====================
    path('', subject_list, name='subject_list'),  # List all subjects
    path('exam/<int:subject_id>/', start_exam, name='start_exam'),  # Take exam
    path('result/', result_view, name='result'),  # Redirect to latest exam review

    # =====================
    # Review page for exam answers
    # =====================
    path('review/<int:result_id>/', review_exam, name='review_exam'),

    # =====================
    # Teacher Dashboard
    # =====================
    path('teacher/dashboard/', teacher_dashboard, name='teacher_dashboard'),
]
