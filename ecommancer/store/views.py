from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404, redirect
from django.conf import settings
from django.http import JsonResponse
from django.db import connection
from .models import Product

def product_list(request):
    products = Product.objects.all()
    return render(request, 'store/product_list.html', {'products': products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'store/product_detail.html', {'product': product})

def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get('cart', {})
    cart[str(pk)] = cart.get(str(pk), 0) + 1
    request.session['cart'] = cart
    return redirect('cart')

def cart_view(request):
    cart = request.session.get('cart', {})
    products = Product.objects.filter(pk__in=[int(k) for k in cart.keys()]) if cart else []
    cart_items = []
    total = 0
    for product in products:
        qty = cart.get(str(product.pk), 0)
        subtotal = product.price * qty
        cart_items.append({'product': product, 'quantity': qty, 'subtotal': subtotal})
        total += subtotal
    return render(request, 'store/cart.html', {'cart_items': cart_items, 'total': total})

def db_debug(request):
    """Temporary debug view: returns DB path, sqlite tables, and settings module."""
    db_name = settings.DATABASES['default']['NAME']
    cur = connection.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cur.fetchall()]
    info = {
        'settings_module': os.environ.get('DJANGO_SETTINGS_MODULE'),
        'db_name': str(db_name),
        'tables': tables,
    }
    return JsonResponse(info)


