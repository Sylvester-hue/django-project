from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', views.loginPage, name='login'),

    path('logout/', views.logoutUser, name='logout'),
    
    path('register/', views.registerUser, name='register'),

    path('', views.profiles, name='profiles'),
    path('profile/<str:pk>/', views.userProfile, name='user-profile'),
   path('account/<str:platform>/', views.userAccount, name='account'),
    path('create-skill/', views.createSkill, name='create-skill'),
    path('update-skill/<str:pk>/', views.updateSkill, name='update-skill'),
    path('delete-skill/<str:pk>/', views.deleteSkill, name='delete-skill'),
    path('update-profile/', views.updateProfile, name='update-profile'),
    path('profile-picture/<str:pk>/', views.profilePicture, name='profile-picture'),
    path('inbox/', views.inbox, name='inbox'),
    path('send-message/<str:pk>/', views.sendMessage, name='send-message'),
    path('delete-message/<str:pk>/', views.deleteMessage, name='delete_message'),
    path('forget-password/', views.forgetPassword, name='forget-password'),
    path('reset-password/', views.forgetPassword , name='reset-password'),
    path('password_reset_confirm/<uidb64>/<token>/', views.reset_password_confirm, name='password_reset_confirm'),
    
   
]