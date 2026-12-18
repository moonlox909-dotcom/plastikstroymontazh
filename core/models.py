from django.conf import settings
from django.db import models

class Service(models.Model):
    title = models.CharField("Название", max_length=140)
    slug = models.SlugField(unique=True)
    short_description = models.CharField("Краткое описание", max_length=240)
    description = models.TextField("Описание")
    price_from = models.PositiveIntegerField("Цена от, ₽", default=0)
    image_url = models.URLField("Ссылка на изображение", blank=True)
    is_active = models.BooleanField("Показывать", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["title"]
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"
    def __str__(self):
        return self.title

class CustomerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField("Телефон", max_length=30, blank=True)
    class Meta:
        verbose_name = "Профиль клиента"
        verbose_name_plural = "Профили клиентов"
    def __str__(self):
        return self.user.get_username()

class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новая"
        CONFIRMED = "confirmed", "Подтверждена"
        IN_PROGRESS = "in_progress", "В работе"
        COMPLETED = "completed", "Завершена"
        CANCELLED = "cancelled", "Отменена"
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="orders")
    name = models.CharField("Имя", max_length=120)
    phone = models.CharField("Телефон", max_length=30)
    address = models.CharField("Адрес объекта", max_length=250, blank=True)
    comment = models.TextField("Комментарий", blank=True, max_length=2000)
    status = models.CharField("Статус", max_length=20, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField("Создана", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлена", auto_now=True)
    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"
    def __str__(self):
        return f"Заявка №{self.pk} — {self.name}"

class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="status_history")
    old_status = models.CharField("Предыдущий статус", max_length=20, blank=True)
    new_status = models.CharField("Новый статус", max_length=20, choices=Order.Status.choices)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    note = models.CharField("Комментарий", max_length=250, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["created_at"]
        verbose_name = "История статусов"
        verbose_name_plural = "История статусов"

class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField("Действие", max_length=100)
    object_type = models.CharField(max_length=80, blank=True)
    object_id = models.CharField(max_length=40, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Журнал действий"
        verbose_name_plural = "Журнал действий"
