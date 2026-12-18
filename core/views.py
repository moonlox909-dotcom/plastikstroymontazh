from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_POST
from .forms import RegisterForm, OrderForm
from .models import Service, Order, OrderStatusHistory, AuditLog

def client_ip(request):
    return request.META.get("REMOTE_ADDR")

def log_action(request, action, obj=None, details=None):
    AuditLog.objects.create(
        actor=request.user if request.user.is_authenticated else None,
        action=action, object_type=obj.__class__.__name__ if obj else "",
        object_id=str(obj.pk) if obj else "", ip_address=client_ip(request),
        details=details or {}
    )

def home(request):
    services = Service.objects.filter(is_active=True)[:3]
    return render(request, "core/home.html", {"services": services})

def service_list(request):
    return render(request, "core/service_list.html", {"services": Service.objects.filter(is_active=True)})

def service_detail(request, slug):
    service = get_object_or_404(Service, slug=slug, is_active=True)
    return render(request, "core/service_detail.html", {"service": service})

def register(request):
    if request.user.is_authenticated:
        return redirect("account")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        log_action(request, "registration")
        messages.success(request, "Регистрация прошла успешно. Добро пожаловать!")
        return redirect("account")
    return render(request, "registration/register.html", {"form": form})

class LoginViewWithAudit(LoginView):
    template_name = "registration/login.html"
    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(self.request, "login")
        return response

@require_POST
def logout_view(request):
    log_action(request, "logout")
    logout(request)
    return redirect("home")

@login_required
def account(request):
    orders = Order.objects.filter(customer=request.user).select_related("service")
    return render(request, "core/account.html", {"orders": orders})

@login_required
def create_order(request):
    form = OrderForm(request.POST or None, initial={"service": request.GET.get("service")})
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            order = form.save(commit=False)
            order.customer = request.user
            order.name = order.name.strip()
            order.phone = order.phone.strip()
            order.save()
            OrderStatusHistory.objects.create(order=order, new_status=Order.Status.NEW, changed_by=request.user, note="Заявка создана")
            log_action(request, "order_created", order)
        messages.success(request, f"Заявка №{order.pk} отправлена. Мы свяжемся с вами.")
        return redirect("account")
    return render(request, "core/order_form.html", {"form": form})

def staff_check(user):
    return user.is_authenticated and user.is_staff

@user_passes_test(staff_check)
def staff_orders(request):
    orders = Order.objects.select_related("customer", "service").all()
    logs = AuditLog.objects.select_related("actor")[:30]
    return render(request, "core/staff_orders.html", {"orders": orders, "logs": logs})

@require_POST
@user_passes_test(staff_check)
def update_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get("status")
    allowed = dict(Order.Status.choices)
    if new_status not in allowed:
        messages.error(request, "Недопустимый статус.")
        return redirect("staff_orders")
    old = order.status
    if old != new_status:
        with transaction.atomic():
            order.status = new_status
            order.save(update_fields=["status", "updated_at"])
            OrderStatusHistory.objects.create(order=order, old_status=old, new_status=new_status, changed_by=request.user)
            log_action(request, "order_status_changed", order, {"from": old, "to": new_status})
        messages.success(request, f"Статус заявки №{order.pk} обновлён.")
    return redirect("staff_orders")

def contacts(request):
    return render(request, "core/contacts.html")

def privacy(request):
    return render(request, "core/privacy.html")
