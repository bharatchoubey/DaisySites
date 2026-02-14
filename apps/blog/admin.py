from django.contrib import admin
from django.utils.html import format_html
from .models import BlogCategory, BlogPost, BlogImage, BlogComment


class BlogImageInline(admin.TabularInline):
    model = BlogImage
    extra = 1
    fields = ['image', 'caption', 'order', 'image_preview']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:60px; border-radius:6px;" />', obj.image.url
            )
        return '-'
    image_preview.short_description = 'Preview'


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'post_count']
    prepopulated_fields = {'slug': ('name',)}

    def post_count(self, obj):
        return obj.posts.filter(status='published').count()
    post_count.short_description = 'Published Posts'


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'status', 'featured', 'tag_display', 'published_at']
    list_filter = ['status', 'category', 'featured', 'created_at']
    search_fields = ['title', 'content', 'tags']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'created_at'
    inlines = [BlogImageInline]
    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'author', 'category', 'status', 'featured')
        }),
        ('Content', {
            'fields': ('featured_image', 'excerpt', 'content')
        }),
        ('Metadata', {
            'fields': ('tags', 'published_at'),
            'classes': ('collapse',),
        }),
    )

    def tag_display(self, obj):
        return obj.tags[:50] + '...' if len(obj.tags) > 50 else obj.tags
    tag_display.short_description = 'Tags'


@admin.register(BlogImage)
class BlogImageAdmin(admin.ModelAdmin):
    list_display = ['post', 'caption', 'order', 'image_preview']
    list_filter = ['post']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:60px; border-radius:6px;" />', obj.image.url
            )
        return '-'
    image_preview.short_description = 'Preview'


@admin.register(BlogComment)
class BlogCommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'short_content', 'created_at', 'is_approved']
    list_filter = ['is_approved', 'created_at']
    list_editable = ['is_approved']
    search_fields = ['content', 'user__username']

    def short_content(self, obj):
        return obj.content[:80] + '...' if len(obj.content) > 80 else obj.content
    short_content.short_description = 'Comment'
