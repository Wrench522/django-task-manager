from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import RegistrationForm, TaskForm
from .models import Task


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('dashboard')
    else:
        form = RegistrationForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def dashboard(request):
    tasks = Task.objects.all() if request.user.is_staff else Task.objects.filter(user=request.user)

    return render(request, 'tasks/dashboard.html', {'tasks': tasks})


@login_required
def add_task(request):
    form = TaskForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        task = form.save(commit=False)
        task.user = request.user
        task.save()
        messages.success(request, 'Task added!')
        return redirect('dashboard')

    return render(request, 'tasks/task_form.html', {'form': form, 'heading': 'Add Task'})


@login_required
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if not request.user.is_staff and task.user != request.user:
        return redirect('dashboard')

    form = TaskForm(request.POST or None, instance=task)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Task updated!')
        return redirect('dashboard')

    return render(request, 'tasks/task_form.html', {'form': form, 'heading': 'Edit Task'})


@login_required
def delete_task(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)

        if request.user.is_staff or task.user == request.user:
            task.delete()
            messages.success(request, 'Task deleted!')

    return redirect('dashboard')
