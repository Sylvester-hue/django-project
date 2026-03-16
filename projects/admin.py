from django.contrib import admin
from django.db import models 
from .models import Comments, Project, Review, Tag
# Register your models here.
admin.site.register(Project)
admin.site.register(Review)
admin.site.register(Tag)
admin.site.register(Comments)