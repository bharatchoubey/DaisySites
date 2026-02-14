from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import BlogPost, BlogCategory, BlogComment


def blog_list(request):
    """List all published blog posts with optional search & category filter."""
    posts = BlogPost.objects.filter(status='published').select_related('author', 'category')
    categories = BlogCategory.objects.all()

    # Search
    query = request.GET.get('q', '').strip()
    if query:
        posts = posts.filter(
            Q(title__icontains=query) |
            Q(excerpt__icontains=query) |
            Q(content__icontains=query) |
            Q(tags__icontains=query)
        )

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
        'search_query': query,
    }
    return render(request, 'blog/blog_list.html', context)


def blog_detail(request, slug):
    """View a single blog post with gallery images and comments."""
    post = get_object_or_404(
        BlogPost.objects.select_related('author', 'category'),
        slug=slug,
        status='published'
    )
    comments = post.comments.filter(is_approved=True).select_related('user')
    gallery_images = post.images.all()
    related_posts = BlogPost.objects.filter(
        status='published',
        category=post.category
    ).exclude(id=post.id).select_related('author')[:3]

    context = {
        'post': post,
        'comments': comments,
        'gallery_images': gallery_images,
        'related_posts': related_posts,
    }
    return render(request, 'blog/blog_detail.html', context)


@login_required
@require_POST
def add_comment(request, slug):
    """Add a comment to a blog post - POST only."""
    post = get_object_or_404(BlogPost, slug=slug, status='published')

    content = (request.POST.get('content') or '').strip()

    if not content:
        messages.error(request, 'Please enter a comment.')
    elif len(content) > 5000:
        messages.error(request, 'Comment is too long. Please keep it under 5000 characters.')
    else:
        BlogComment.objects.create(
            post=post,
            user=request.user,
            content=content
        )
        messages.success(request, 'Your comment has been added!')

    return redirect('blog:blog_detail', slug=slug)


def category_posts(request, slug):
    """View posts in a specific category with pagination."""
    category = get_object_or_404(BlogCategory, slug=slug)
    posts = BlogPost.objects.filter(
        status='published', category=category
    ).select_related('author', 'category')

    # Pagination
    paginator = Paginator(posts, 6)
    page = request.GET.get('page')
    posts = paginator.get_page(page)

    context = {
        'category': category,
        'posts': posts,
    }
    return render(request, 'blog/category_posts.html', context)
