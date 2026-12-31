from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Project, Task
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm


@login_required(login_url='login')
def home(request):
    projects = Project.objects.filter(
        created_by=request.user
    ).prefetch_related('tasks').order_by('-created_at')

    return render(request, 'tasks/home.html', {'projects': projects})

@login_required(login_url='login')
def create_project(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')

        if name:
            Project.objects.create(
                name=name,
                description=description,
                created_by=request.user
            )
            return redirect('home')

    return render(request, 'tasks/create_project.html')
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        return render(request, 'tasks/login.html', {
            'error': 'Invalid username or password'
        })

    return render(request, 'tasks/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'tasks/register.html', {'form': form})
@login_required(login_url='login')
def create_task(request):
    projects = Project.objects.filter(created_by=request.user)

    if request.method == 'POST':
        project_id = request.POST.get('project')
        title = request.POST.get('title')
        description = request.POST.get('description')
        priority = request.POST.get('priority')
        due_date = request.POST.get('due_date')

        project = get_object_or_404(
            projects,
            id=project_id
        )

        if title:
            Task.objects.create(
                project=project,
                title=title,
                description=description,
                assigned_to=request.user,
                priority=priority,
                due_date=due_date or None
            )

            return redirect('home')

    return render(request, 'tasks/create_task.html', {
        'projects': projects
    })
@login_required(login_url='login')
def edit_task(request, task_id):
    task = get_object_or_404(
        Task,
        id=task_id,
        project__created_by=request.user
    )

    if request.method == 'POST':
        task.title = request.POST.get('title')
        task.description = request.POST.get('description')
        task.status = request.POST.get('status')
        task.priority = request.POST.get('priority')
        task.due_date = request.POST.get('due_date') or None

        task.save()
        return redirect('home')

    return render(request, 'tasks/edit_task.html', {
        'task': task
    })
@login_required(login_url='login')
def delete_task(request, task_id):
    task = get_object_or_404(
        Task,
        id=task_id,
        project__created_by=request.user
    )

    if request.method == 'POST':
        task.delete()
        return redirect('home')

    return render(request, 'tasks/delete_task.html', {'task': task})