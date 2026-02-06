import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Q
from .models import Product, Category, Review, Testimonial
from apps.carousel.models import CarouselSlide


def get_cart_items_json(user):
    """Get JSON string of product_id: quantity for logged-in user's cart"""
    cart_items = {}
    if user.is_authenticated:
        from apps.cart.models import Cart
        try:
            cart = Cart.objects.get(user=user)
            for item in cart.items.all():
                cart_items[str(item.product_id)] = item.quantity
        except Cart.DoesNotExist:
            pass
    return json.dumps(cart_items)


def home(request):
    """Homepage view with best sellers, trending products, and testimonials"""
    # Carousel slides - latest 5 active slides
    carousel_slides = CarouselSlide.objects.filter(is_active=True).order_by('display_order', '-created_at')[:5]
    # Best sellers - top 4 products with highest stock (popular items kept in stock)
    best_sellers = Product.objects.filter(is_active=True).order_by('-stock', '-created_at')[:4]
    # Trending products - featured or discounted products, latest first
    trending_products = Product.objects.filter(
        is_active=True
    ).filter(
        Q(featured=True) | Q(discount_price__isnull=False)
    ).order_by('-created_at')[:8]
    # Only show 3 latest 5-star testimonials
    testimonials = Testimonial.objects.filter(is_active=True, rating=5).order_by('-created_at')[:3]
    # Get cart items for current user
    cart_items_json = get_cart_items_json(request.user)
    
    context = {
        'carousel_slides': carousel_slides,
        'best_sellers': best_sellers,
        'trending_products': trending_products,
        'testimonials': testimonials,
        'cart_items_json': cart_items_json,
    }
    return render(request, 'products/home.html', context)


def product_list(request):
    """Product listing view with filters"""
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()
    
    # Filter by category
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    # Get cart items for current user
    cart_items_json = get_cart_items_json(request.user)
    
    context = {
        'products': products,
        'categories': categories,
        'cart_items_json': cart_items_json,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    """Product detail view"""
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related_products = Product.objects.filter(
        category=product.category, 
        is_active=True
    ).exclude(id=product.id)[:4]
    
    # Get cart items for current user
    cart_items_json = get_cart_items_json(request.user)
    
    context = {
        'product': product,
        'related_products': related_products,
        'cart_items_json': cart_items_json,
    }
    return render(request, 'products/product_detail.html', context)


def category_products(request, slug):
    """Category-specific product listing"""
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category, is_active=True)
    
    context = {
        'category': category,
        'products': products,
    }
    return render(request, 'products/category_products.html', context)


@login_required
@require_POST
def add_review(request, slug):
    """Add a review to a product - POST only"""
    product = get_object_or_404(Product, slug=slug, is_active=True)
    
    rating = request.POST.get('rating')
    comment = (request.POST.get('comment') or '').strip()
    
    # Validate rating is an integer between 1-5
    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            raise ValueError
    except (ValueError, TypeError):
        messages.error(request, 'Rating must be between 1 and 5.')
        return redirect('products:product_detail', slug=slug)
    
    # Validate comment
    if not comment:
        messages.error(request, 'Please provide a comment with your review.')
        return redirect('products:product_detail', slug=slug)
    
    if len(comment) > 2000:
        messages.error(request, 'Comment is too long. Please keep it under 2000 characters.')
        return redirect('products:product_detail', slug=slug)
    
    # Check if user already reviewed this product
    existing_review = Review.objects.filter(product=product, user=request.user).first()
    if existing_review:
        existing_review.rating = rating
        existing_review.comment = comment
        existing_review.save()
        messages.success(request, 'Your review has been updated!')
    else:
        Review.objects.create(
            product=product,
            user=request.user,
            rating=rating,
            comment=comment
        )
        messages.success(request, 'Thank you for your review!')
    
    return redirect('products:product_detail', slug=slug)
