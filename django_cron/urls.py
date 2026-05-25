from django.urls import path
from django_cron import views

app_name = 'django_cron'
urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('job/<str:code>/', views.JobDetailView.as_view(), name='job_detail'),
    path('run/<int:pk>/', views.RunDetailView.as_view(), name='run_detail'),
    path('jobs-partial/', views.JobsPartialView.as_view(), name='jobs_partial'),
]
