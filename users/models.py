from django.db import models
from django.contrib.auth.models import User
# Create your models here.
import uuid

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver


class Profile(models.Model):
   user = models.OneToOneField(User, 
                               on_delete=models.CASCADE, null=True, blank=True)
   name= models.CharField(max_length=200, null=True, blank=True)
   email= models.EmailField(max_length=500, null=True, blank=True)
   username= models.CharField(max_length=200, null=True, blank=True)
   location= models.CharField(max_length=200, null=True, blank=True)    
   short_intro= models.CharField(max_length=200, null=True, blank=True)
   bio= models.TextField(null=True, blank=True)
   profile_image= models.ImageField(null=True, blank=True, upload_to='profiles/', default="profiles/user-default.png")
   social_github= models.CharField(max_length=200, null=True, blank=True)
   social_twitter= models.CharField(max_length=200, null=True, blank=True)
   social_linkedin= models.CharField(max_length=200, null=True, blank=True)
   social_youtube= models.CharField(max_length=200, null=True, blank=True)
   created_at = models.DateTimeField(auto_now_add=True) 
   id = models.UUIDField(default=uuid.uuid4, unique=True,
                           primary_key=True, editable=False)
   def __str__(self):
       return str(self.username)
   
class Skill(models.Model):
    owner = models.ForeignKey(Profile, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    id = models.UUIDField(default=uuid.uuid4, unique=True,
                            primary_key=True, editable=False)
       
    def __str__(self):
        return str(self.name)
    
class Message(models.Model):
    sender = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,null=True, blank=True,
        related_name="messages_sent"
    )
    recipient = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,null=True, blank=True,
        related_name="messages_received"
    )
    subject = models.CharField(max_length=200)
    body = models.TextField(default="", null=True, blank=False)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    id = models.UUIDField(default=uuid.uuid4, unique=True,
                            primary_key=True, editable=False)
    

    def __str__(self):
        return f"{self.subject} ({self.sender} → {self.recipient})"
    
    