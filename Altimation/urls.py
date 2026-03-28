from django.contrib import admin
from django.urls import path
from altapp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/post-job/', views.post_job, name='post_job'),
    path('dashboard/applications/', views.applications_view, name='applications'),
    path('dashboard/profile/', views.profile_view, name='profile'),
    path('dashboard/saved/', views.saved_view, name='saved'),
    path('search/', views.search_view, name='search'),
    path('opportunity/<int:pk>/', views.opportunity_detail, name='opportunity_detail'),
]
