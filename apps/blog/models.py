import math
from django.db import models
from django.conf import settings
from django.utils.text import slugify
from apps.products.validators import validate_image_file


class BlogCategory(models.Model):
    """Blog post categories"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'Blog Categories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class BlogPost(models.Model):
    """Blog posts"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blog_posts'
    )
    category = models.ForeignKey(
        BlogCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='posts'
    )
    featured_image = models.ImageField(
        upload_to='blog/',
        blank=True,
        null=True,
        validators=[validate_image_file],
        help_text="Blog post featured/cover image (max 5MB, JPG/PNG/WEBP/GIF only)"
    )
    excerpt = models.TextField(max_length=300, help_text='Brief summary of the post')
    content = models.TextField()
    tags = models.CharField(
        max_length=300,
        blank=True,
        help_text="Comma-separated tags (e.g. skincare, tips, wellness)"
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-published_at', '-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    @property
    def reading_time(self):
        """Estimated reading time in minutes (avg 200 words/min)."""
        word_count = len(self.content.split())
        minutes = max(1, math.ceil(word_count / 200))
        return minutes

    @property
    def tag_list(self):
        """Return tags as a clean list."""
        if not self.tags:
            return []
        return [t.strip() for t in self.tags.split(',') if t.strip()]


class BlogImage(models.Model):
    """Additional images for a blog post (gallery)."""
    post = models.ForeignKey(
        BlogPost,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(
        upload_to='blog/gallery/',
        validators=[validate_image_file],
        help_text="Additional image for the post (max 5MB)"
    )
    caption = models.CharField(max_length=200, blank=True, help_text="Optional image caption")
    order = models.PositiveIntegerField(default=0, help_text="Display order (lower = first)")

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Blog Image'
        verbose_name_plural = 'Blog Images'

    def __str__(self):
        return f'Image for "{self.post.title}" (#{self.order})'


class BlogComment(models.Model):
    """Comments on blog posts"""
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Comment by {self.user.username} on {self.post.title}'
