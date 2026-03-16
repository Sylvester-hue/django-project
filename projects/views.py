from .models import Profile
from django.shortcuts import render, redirect
from .models import Project, Comments
from django.contrib.auth.decorators import login_required
from .forms import ProjectForm, CommentsForm

# Create your views here.
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from .forms import CommentsForm, ProjectForm
from .models import Comments
    
@login_required(login_url='login')  
def projects(request):
   projects = Project.objects.all()
   search_query = ''
   if request.method == 'POST':
       search_query = request.POST['search_query']
       projects = Project.objects.filter(title__icontains=search_query) 
   context={'projects': projects, 
            'search_query': search_query
            }
   return render(request, 'projects/projects.html',context)

@login_required(login_url='login')

def project(request, pk):
    projectObj = Project.objects.get(id=pk)
    form = CommentsForm()
    if request.method == 'POST':
        form = CommentsForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.project = projectObj
            comment.save()
        return redirect('project', pk=pk)
    return render (request, 'projects/single-project.html', {'project': projectObj, 'form': form})

def deleteComment(request, pk):
    comment = Comments.objects.get(id=pk)
    project_id = comment.project.id 
    if request.method == 'POST':
        comment.delete()
        return redirect('project', pk=project_id)
    context = {'object': comment}
    return render(request, 'projects/delete_comment.html', context)

def Comment(request, pk):
    project = Project.objects.get(id=pk)
    form = CommentsForm()
    project_comments = project.comments_set.all()
    sender_name = request.user.profile.name if request.user.is_authenticated else 'Anonymous'
    if request.method == 'POST':
        form = CommentsForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.project = project
            comment.sender_name = sender_name
            comment.save()

        return redirect('project', pk=pk)
    context = {'form': form, 'project_comments': project_comments}
    return render(request, 'projects/single-project.html', context)
    



@login_required(login_url='login')
def createProject(request):
    form = ProjectForm()
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            #form.save()

            project = form.save(commit=False)
            project.owner = request.user.profile   # automatically set profile as owner of the project
            project.save()
            form.save_m2m()  # if you have many-to-many fields like tags
            return redirect('projects')   
    context = {'form': form}
    return render (request, 'projects/project_form.html', context)

@login_required(login_url='login')
def updateProject(request, pk):
    project = Project.objects.get(id=pk)
    form = ProjectForm(instance=project)
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES, instance=project)
        if form.is_valid():
            form.save()
            return redirect('projects')   
    context = {'form': form}
    return render (request, 'projects/project_form.html', context)

@login_required(login_url='login')
def deleteProject(request, pk):
   project = Project.objects.get(id=pk)
   if request.method == 'POST':
      project.delete()
      return redirect('projects')
   context = {'object': project}
   return render(request, 'projects/delete_template.html', context)   
