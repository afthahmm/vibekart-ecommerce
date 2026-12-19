from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from customers.models import Customer
from orders.models import Order
from product.models import Product

from .decorators import staff_required
from .forms import ProductForm, UserCreateForm

PAGE_SIZE = 10


def _paginate(request, queryset):
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)
    return page, params.urlencode()


# ---------- Login / logout ----------

def login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('dashboard:overview')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if not user.is_staff:
                form.add_error(None, "This account doesn't have dashboard access.")
            else:
                login(request, user)
                next_url = request.POST.get('next', '')
                if next_url and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                ):
                    return redirect(next_url)
                return redirect('dashboard:overview')
    else:
        form = AuthenticationForm(request)

    return render(request, 'dashboard/login.html', {
        'form': form,
        'next': request.GET.get('next', ''),
    })


@require_POST
def logout_view(request):
    logout(request)
    return redirect('dashboard:login')


# ---------- Overview ----------

@staff_required
def overview(request):
    context = {
        'section': 'overview',
        'live_products': Product.objects.filter(delete_status=Product.LIVE).count(),
        'removed_products': Product.objects.filter(delete_status=Product.DELETE).count(),
        'active_users': User.objects.filter(is_active=True).count(),
        'orders_to_process': Order.objects.filter(order_status=Order.ORDER_CONFIRMED).count(),
        'recent_products': Product.objects.filter(delete_status=Product.LIVE).order_by('-id')[:5],
    }
    return render(request, 'dashboard/overview.html', context)


# ---------- Products ----------

@staff_required
def product_list(request):
    status = 'removed' if request.GET.get('status') == 'removed' else 'live'
    q = request.GET.get('q', '').strip()

    products = Product.objects.order_by('-id')
    if status == 'removed':
        products = products.filter(delete_status=Product.DELETE)
    else:
        products = products.filter(delete_status=Product.LIVE)
    if q:
        products = products.filter(title__icontains=q)

    page, querystring = _paginate(request, products)
    return render(request, 'dashboard/product_list.html', {
        'section': 'products',
        'page': page,
        'querystring': querystring,
        'status': status,
        'q': q,
    })


@staff_required
def product_add(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'"{product.title}" was added.')
            return redirect('dashboard:product_list')
    else:
        form = ProductForm()
    return render(request, 'dashboard/product_form.html', {
        'section': 'products',
        'form': form,
        'heading': 'Add product',
        'submit_label': 'Add product',
    })


@staff_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{product.title}" was updated.')
            return redirect('dashboard:product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'dashboard/product_form.html', {
        'section': 'products',
        'form': form,
        'product': product,
        'heading': 'Edit product',
        'submit_label': 'Save changes',
    })


@staff_required
@require_POST
def product_remove(request, pk):
    # Soft delete: the product disappears from the store but old orders keep working.
    product = get_object_or_404(Product, pk=pk)
    product.delete_status = Product.DELETE
    product.save(update_fields=['delete_status', 'updated_at'])
    messages.success(request, f'"{product.title}" was removed from the store.')
    return redirect('dashboard:product_list')


@staff_required
@require_POST
def product_restore(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete_status = Product.LIVE
    product.save(update_fields=['delete_status', 'updated_at'])
    messages.success(request, f'"{product.title}" is live in the store again.')
    return redirect(f"{reverse('dashboard:product_list')}?status=removed")


# ---------- Users ----------

@staff_required
def user_list(request):
    status = 'removed' if request.GET.get('status') == 'removed' else 'active'
    q = request.GET.get('q', '').strip()

    users = User.objects.select_related('customer_profile').order_by('-date_joined')
    users = users.filter(is_active=(status == 'active'))
    if q:
        users = users.filter(
            Q(username__icontains=q)
            | Q(email__icontains=q)
            | Q(customer_profile__phone__icontains=q)
        )

    page, querystring = _paginate(request, users)
    return render(request, 'dashboard/user_list.html', {
        'section': 'users',
        'page': page,
        'querystring': querystring,
        'status': status,
        'q': q,
    })


@staff_required
def user_add(request):
    can_create_staff = request.user.is_superuser
    if request.method == 'POST':
        form = UserCreateForm(request.POST, can_create_staff=can_create_staff)
        if form.is_valid():
            data = form.cleaned_data
            with transaction.atomic():
                user = User.objects.create_user(
                    username=data['username'],
                    email=data['email'],
                    password=data['password'],
                )
                if can_create_staff and data.get('is_staff'):
                    user.is_staff = True
                    user.save(update_fields=['is_staff'])
                Customer.objects.create(
                    user=user,
                    name=data['username'],
                    address=data['address'],
                    phone=data['phone'],
                )
            messages.success(request, f'User "{user.username}" was added.')
            return redirect('dashboard:user_list')
    else:
        form = UserCreateForm(can_create_staff=can_create_staff)
    return render(request, 'dashboard/user_form.html', {
        'section': 'users',
        'form': form,
    })


def _can_manage(request, target):
    """Return an error message if the current staff member may not change `target`."""
    if target.pk == request.user.pk:
        return "You can't remove your own account."
    if (target.is_staff or target.is_superuser) and not request.user.is_superuser:
        return "Only a superuser can remove or restore staff accounts."
    return None


@staff_required
@require_POST
def user_remove(request, pk):
    # Deactivate instead of deleting: old orders stay intact and the user can be restored.
    target = get_object_or_404(User, pk=pk)
    error = _can_manage(request, target)
    if error:
        messages.error(request, error)
        return redirect('dashboard:user_list')

    with transaction.atomic():
        target.is_active = False
        target.save(update_fields=['is_active'])
        Customer.objects.filter(user=target).update(delete_status=Customer.DELETE)
    messages.success(request, f'User "{target.username}" was removed and can no longer log in.')
    return redirect('dashboard:user_list')


@staff_required
@require_POST
def user_restore(request, pk):
    target = get_object_or_404(User, pk=pk)
    error = _can_manage(request, target)
    if error:
        messages.error(request, error)
        return redirect('dashboard:user_list')

    with transaction.atomic():
        target.is_active = True
        target.save(update_fields=['is_active'])
        Customer.objects.filter(user=target).update(delete_status=Customer.LIVE)
    messages.success(request, f'User "{target.username}" was restored.')
    return redirect('dashboard:user_list')


# ---------- Orders ----------

# URL slug -> order status. Carts (CART_STAGE) are not orders yet, so they are never listed.
ORDER_STATUS_SLUGS = {
    'confirmed': Order.ORDER_CONFIRMED,
    'processed': Order.ORDER_PROCESSED,
    'delivered': Order.ORDER_DELIVERED,
    'rejected': Order.ORDER_REJECTED,
}

# Which status changes are allowed from each status. Delivered and rejected are final.
ORDER_TRANSITIONS = {
    Order.ORDER_CONFIRMED: [
        (Order.ORDER_PROCESSED, 'Mark as processed', 'btn-primary'),
        (Order.ORDER_REJECTED, 'Reject order', 'btn-danger'),
    ],
    Order.ORDER_PROCESSED: [
        (Order.ORDER_DELIVERED, 'Mark as delivered', 'btn-primary'),
        (Order.ORDER_REJECTED, 'Reject order', 'btn-danger'),
    ],
}


def _placed_orders():
    return Order.objects.exclude(order_status=Order.CART_STAGE)


@staff_required
def order_list(request):
    status = request.GET.get('status', 'all')
    if status not in ORDER_STATUS_SLUGS:
        status = 'all'
    q = request.GET.get('q', '').strip().lstrip('#')

    orders = (
        _placed_orders()
        .select_related('owner__user')
        .annotate(item_count=Count('added_items'))
        .order_by('-created_at')
    )
    if status != 'all':
        orders = orders.filter(order_status=ORDER_STATUS_SLUGS[status])
    if q:
        condition = (
            Q(owner__user__username__icontains=q)
            | Q(owner__name__icontains=q)
            | Q(owner__phone__icontains=q)
        )
        if q.isdigit():
            condition |= Q(pk=int(q))
        orders = orders.filter(condition)

    counts = dict(
        _placed_orders().order_by().values_list('order_status').annotate(total=Count('id'))
    )
    tabs = [{'slug': 'all', 'label': 'All', 'count': sum(counts.values())}]
    for slug, value in ORDER_STATUS_SLUGS.items():
        tabs.append({'slug': slug, 'label': slug.title(), 'count': counts.get(value, 0)})

    page, querystring = _paginate(request, orders)
    return render(request, 'dashboard/order_list.html', {
        'section': 'orders',
        'page': page,
        'querystring': querystring,
        'status': status,
        'tabs': tabs,
        'q': q,
    })


@staff_required
def order_detail(request, pk):
    order = get_object_or_404(_placed_orders().select_related('owner__user'), pk=pk)

    rows = []
    for item in order.added_items.select_related('product').order_by('id'):
        price = item.product.price if item.product else None
        rows.append({
            'item': item,
            'price': price,
            'line_total': price * item.quantity if price is not None else None,
        })

    return render(request, 'dashboard/order_detail.html', {
        'section': 'orders',
        'order': order,
        'rows': rows,
        'actions': ORDER_TRANSITIONS.get(order.order_status, []),
    })


@staff_required
@require_POST
def order_update_status(request, pk):
    with transaction.atomic():
        order = get_object_or_404(_placed_orders().select_for_update(), pk=pk)
        try:
            new_status = int(request.POST.get('status', ''))
        except ValueError:
            new_status = None

        allowed = [value for value, _label, _css in ORDER_TRANSITIONS.get(order.order_status, [])]
        if new_status not in allowed:
            messages.error(request, "That status change isn't allowed for this order.")
        else:
            order.order_status = new_status
            order.save(update_fields=['order_status', 'updated_at'])
            messages.success(
                request,
                f'Order #{order.pk} is now "{order.get_order_status_display()}".',
            )
    return redirect('dashboard:order_detail', pk=pk)
