from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import BlogPost, BlogCategory, BlogComment


def blog_list(request):
    """List all published blog posts"""
    posts = BlogPost.objects.filter(status='published')
    categories = BlogCategory.objects.all()
    
    # Filter by category
    category_slug = request.GET.get('category')
    if category_slug:
        posts = posts.filter(category__slug=category_slug)
    
    # Pagination
    paginator = Paginator(posts, 6)
    page = request.GET.get('page')
    posts = paginator.get_page(page)
    
    context = {
        'posts': posts,
        'categories': categories,
    }
    return render(request, 'blog/blog_list.html', context)


def blog_detail(request, slug):
    """View a single blog post"""
    post = get_object_or_404(BlogPost, slug=slug, status='published')
    comments = post.comments.filter(is_approved=True)
    related_posts = BlogPost.objects.filter(
        status='published',
        category=post.category
    ).exclude(id=post.id)[:3]
    
    context = {
        'post': post,
        'comments': comments,
        'related_posts': related_posts,
    }
    return render(request, 'blog/blog_detail.html', context)


@login_required
def add_comment(request, slug):
    """Add a comment to a blog post"""
    post = get_object_or_404(BlogPost, slug=slug, status='published')
    
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            BlogComment.objects.create(
                post=post,
                user=request.user,
                content=content
            )
            messages.success(request, 'Your comment has been added!')
        else:
            messages.error(request, 'Please enter a comment.')
    
    return redirect('blog:blog_detail', slug=slug)


def category_posts(request, slug):
    """View posts in a specific category"""
    category = get_object_or_404(BlogCategory, slug=slug)
    posts = BlogPost.objects.filter(status='published', category=category)
    
    # Pagination
    paginator = Paginator(posts, 6)
    page = request.GET.get('page')
    posts = paginator.get_page(page)
    
    context = {
        'category': category,
        'posts': posts,
    }
    return render(request, 'blog/category_posts.html', context)
