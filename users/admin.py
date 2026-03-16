

from email.message import Message

from django.contrib import admin
from .models import  Message

# Register your models here.
from .models import Profile, Skill

admin.site.register(Profile)
admin.site.register(Skill)
admin.site.register(Message) 