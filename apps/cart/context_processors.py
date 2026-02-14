from .models import Cart, SiteLogo


def cart_count(request):
    """Make cart item count available in all templates."""
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.get(user=request.user)
            return {'cart_count': cart.total_items}
        except Cart.DoesNotExist:
            pass
    return {'cart_count': 0}


def site_logo(request):
    """Make the active site logo available in all templates."""
    logo = SiteLogo.get_active()
    return {'site_logo': logo}
