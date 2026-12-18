from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import CustomerProfile, Order, Service

class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, label="Имя")
    email = forms.EmailField(label="Электронная почта")
    phone = forms.CharField(max_length=30, label="Телефон")
    class Meta:
        model = User
        fields = ("username", "first_name", "email", "phone", "password1", "password2")
        labels = {"username": "Логин", "password1": "Пароль", "password2": "Повторите пароль"}
    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Пользователь с такой почтой уже зарегистрирован.")
        return email
    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data["first_name"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            CustomerProfile.objects.create(user=user, phone=self.cleaned_data["phone"])
        return user

class OrderForm(forms.ModelForm):
    consent = forms.BooleanField(label="Согласен(на) на обработку персональных данных", required=True)
    class Meta:
        model = Order
        fields = ("service", "name", "phone", "address", "comment")
        labels = {"service": "Услуга", "name": "Ваше имя", "phone": "Телефон", "address": "Адрес объекта", "comment": "Комментарий"}
        widgets = {"comment": forms.Textarea(attrs={"rows": 4})}
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.filter(is_active=True)
    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 10 or len(digits) > 15:
            raise forms.ValidationError("Укажите корректный номер телефона.")
        return phone
