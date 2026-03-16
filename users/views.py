import email
from email.message import Message
from email.mime import message 
from multiprocessing import context
from sys import platform
from django.core.mail import send_mail
from requests import request    
from .models import Profile, Skill, Message
from .forms import CustomPasswordResetForm, CustomUserCreationForm, ProfileForm, ProfilePictureForm, SkillForm, MessageForm
from django.shortcuts import render, redirect   
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.utils.http import urlsafe_base64_decode
from django.shortcuts import render, redirect
from django.contrib import messages
from django import forms


from projects.forms import ProjectForm
from projects.models import Project
from projects.views import project
from .forms import CustomUserCreationForm, MessageForm, ProfileForm, ProfilePictureForm, SkillForm
from .models import Profile, Skill

# Create your views here.



def loginPage(request):
    user_theme = request.session.get("theme", "light")

    page = 'login'
    if request.user.is_authenticated:
        return redirect('profiles')

    if request.method == 'POST':
        #print(request.POST)
        username = request.POST['username']
        password = request.POST['password'] 

        try:
            user = User.objects.get(username=username)
        except:
            messages.error(request, 'Username does not exist')

        user = authenticate(request, username=username, password=password)  

        if user is not None:
            login(request, user)
            return redirect('profiles')     
        else:
            # Invalid password
            messages.error(request, 'Username or password is incorrect')    
            # User does not exist

    return render(request, 'users/login_register.html', {'page': page, 'theme': user_theme})

def logoutUser(request):
    logout(request)
    messages.info(request, 'User was logged out!')
    return redirect('login')


def registerUser(request):
    page = 'register'
    form = CustomUserCreationForm() 
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = user.username.lower()
            user.save()

            messages.success(request, 'User account was created!')

            login(request, user)
            return redirect('profiles')
        else:
            messages.error(request, 'An error has occurred during registration')  
    context={'page':page, 'form': form}
    return render(request, 'users/login_register.html', context)

def profiles(request):
    profiles = Profile.objects.all()
    search_query = ''
    if request.method == 'POST':
        search_query = request.POST['search_query']
        profiles = Profile.objects.filter(name__icontains=search_query)  # case-insensitive search
    context = {
        'profiles': profiles,
        'search_query': search_query
    }
    return render(request, 'users/profiles.html', context)

def updateProfile(request):
    profile = request.user.profile
    form = ProfileForm(instance=profile)

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('account', platform=platform)

    context = {'form': form}
    return render(request, 'users/profile_form.html', context)

def profilePicture(request, pk):
    profile = Profile.objects.get(id=pk)
    form = ProfilePictureForm(instance=profile)

    if request.method == 'POST':
        form = ProfilePictureForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('account' , platform=platform)

    context = {'form': form}
    return render(request, 'users/profile_picture.html', context)

def userProfile(request, pk):
    profile = Profile.objects.get(id=pk)

    topSkills = profile.skill_set.exclude(description__exact="")

    otherSkills = profile.skill_set.filter(description="")  

    context = {
        'profile': profile,
        'topSkills': topSkills,
        'otherSkills': otherSkills
    }
    return render(request, 'users/user-profile.html', context)  


@login_required(login_url='login')
def userAccount(request, platform):
    profile = request.user.profile
    social_links = {
        "facebook": "https://www.facebook.com/",
        "twitter": "https://twitter.com/",
        "linkedin": "https://www.linkedin.com/",
        "github": "https://github.com/",
        "instagram": "https://www.instagram.com/",
    }
    


    skills = profile.skill_set.all()
    projects = profile.project_set.all()
    
    context = {
        'profile': profile,
        'skills':skills,
        'projects':projects,
        

    }
    if platform in social_links:
        return redirect(social_links[platform])
    else:
        return render(request, 'users/account.html', context)



def createSkill(request):
    form = SkillForm()
    if request.method == 'POST':
        form = SkillForm(request.POST)
        if form.is_valid():
            #form.save()
            skill = form.save(commit=False)
            skill.owner = request.user.profile
            skill.save()
            form.save_m2m()  # if you have many-to-many fields like tags
            return redirect('account')   
    context = {'form': form}
    return render (request, 'users/skills.html', context)


def updateSkill(request, pk):
    skill = Skill.objects.get(id=pk)
    form = SkillForm(instance=skill)
    if request.method == 'POST':
        form = SkillForm(request.POST, instance=skill)
        if form.is_valid():
            form.save()
            return redirect('account')   
    context = {'form': form}
    return render (request, 'users/skills.html', context)


def deleteSkill(request, pk):
   skill = Skill.objects.get(id=pk)
   if request.method == 'POST':
      skill.delete()
      return redirect('account')
   context = {'object': skill}
   return render(request, 'users/delete_template.html', context) 

@login_required(login_url='login')
def inbox(request):
    profile = request.user.profile
    
    # Messages received by this profile
    received_messages = profile.messages_received.all()
    # Mark all received messages as read
    received_messages.filter(is_read=False).update(is_read=True)


    # Messages sent by this profile
    sent_messages = profile.messages_sent.all()
    received_messages.recipient = profile


    # Count unread messages (only received ones matter here)
    unreadCount = received_messages.filter(is_read=False).count()

    context = {
        'received_messages': received_messages,
        'sent_messages': sent_messages,
        'unreadCount': unreadCount,
    }
    return render(request, 'users/inbox.html', context)

@login_required(login_url='login')
def sendMessage(request, pk):
   recipient = Profile.objects.get(id=pk)
   profile= Profile.objects.all()
   form = MessageForm()
   try:
        sender = request.user.profile
   except:
      sender = None

   if request.method == 'POST':
      form = MessageForm(request.POST)
      if form.is_valid():
         message = form.save(commit=False)
         message.sender = sender
         message.recipient = recipient
         message.save()
         send_mail(
             subject='New Message from DevSearch',
             message=f'You have received a new message from {sender.user.username}.',
             from_email=sender.user.email,
             recipient_list=[recipient.user.email],
             fail_silently=False
         )
         messages.success(request, 'Your message was successfully sent!')
         return redirect('inbox', {"profiles": profile})

   context = {'recipient': recipient, 'form': form}
   return render(request, 'users/message_form.html', context)

def deleteMessage(request, pk):
   message = Message.objects.get(id=pk)
   if request.method == 'POST':
      message.delete()
      return redirect('inbox')
   context = {'object': message}
   return render(request, 'users/delete_message.html', context)

def forgetPassword(request):
    form = CustomPasswordResetForm() 
    if request.method == 'POST':
        form = CustomPasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get("email")
            # proceed with your password reset logic
            form.save(request=request, use_https=request.is_secure(), email_template_name='users/password_reset_email.html')  # Use the custom form's save method to send the reset email
        # Implement password reset logic here (e.g., send reset email)
            messages.success(request, 'Password reset instructions have been sent to your email.')
        
            return redirect('login')  # Redirect to a confirmation page or login page
        else:
            messages.error(request, 'An error occurred while trying to reset the password. Please try again.')
        
    return render(request, 'users/reset-password.html', {'form': form})


class CustomSetPassword(forms.Form):
    new_password1 = forms.CharField(widget=forms.PasswordInput)
    new_password2 = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("new_password1")
        p2 = cleaned_data.get("new_password2")
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data


def reset_password_confirm(request, uidb64=None, token=None):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == "POST":
            form = CustomSetPassword(request.POST)
            if form.is_valid():
                new_password = form.cleaned_data["new_password1"]
                user.set_password(new_password)
                
                user.save()
                messages.success(request, "Your password has been reset successfully.")
                  # optional: log them in immediately
                return redirect("login")  # change to your desired redirect
        else:
            form = CustomSetPassword()
        return render(request, "users/reset_password_confirm.html", {"form": form})
    else:
        messages.error(request, "The reset link is invalid or has expired.")
        return redirect("password_reset")

                                                                                                                                                                                  