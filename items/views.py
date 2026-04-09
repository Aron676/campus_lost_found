from django.shortcuts import render, redirect, get_object_or_404
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import ItemPost

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def dashboard_view(request):
    status = request.GET.get('status')

    if status in ['lost', 'found']:
        posts = ItemPost.objects.filter(status=status).order_by('-created_at')
    else:
        posts = ItemPost.objects.all().order_by('-created_at')

    return render(request, 'items/dashboard.html', {'posts': posts})

@login_required
def create_post_view(request):
    if request.method == 'POST':
        status = request.POST.get('status')
        title = request.POST.get('title')
        location = request.POST.get('location')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        ItemPost.objects.create(
            user=request.user,
            status=status,
            title=title,
            location=location,
            description=description,
            image=image
        )
        return redirect('dashboard')

    return render(request, 'items/create_post.html')

@login_required
def delete_post_view(request, post_id):
    post = get_object_or_404(ItemPost, id=post_id, user=request.user)
    if request.method == 'POST':
        post.delete()
        
    return redirect('dashboard')

def post_detail_view(request, post_id):

    post = get_object_or_404(ItemPost, id=post_id)

    return render(request, 'items/post_detail.html', {'post': post})