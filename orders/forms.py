from django import forms
from django.core.validators import RegexValidator
from .models import Order

class OrderCreateForm(forms.ModelForm):
    
    phone_validator = RegexValidator(
        regex=r'^\+?[1-9]\d{1,14}$',
        message="Введите корректный номер телефона"
    )
    
    
    phone = forms.CharField(
        max_length=20,
        required=True,
        validators=[phone_validator],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+375291234567'
        }),
        label="Телефон",
        help_text="Формат: +375291234567"
    )
    
    class Meta:
        model = Order
        fields = ['first_name', 'last_name', 'email', 'address', 'postal_code', 'city', 'phone']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.TextInput(attrs={'class': 'form-control'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'email': 'Email',
            'address': 'Адрес',
            'postal_code': 'Почтовый индекс',
            'city': 'Город',
        }
        error_messages = {
            'email': {
                'invalid': 'Введите корректный адрес email',
            }
        }
    
    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name', '').strip()
        if not first_name:
            raise forms.ValidationError('Поле "Имя" обязательно для заполнения')
        return first_name
    
    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name', '').strip()
        if not last_name:
            raise forms.ValidationError('Поле "Фамилия" обязательно для заполнения')
        return last_name
    
    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip()
        if not email:
            raise forms.ValidationError('Поле "Email" обязательно для заполнения')
        return email
    
    def clean_address(self):
        address = self.cleaned_data.get('address', '').strip()
        if not address:
            raise forms.ValidationError('Поле "Адрес" обязательно для заполнения')
        return address
    
    def clean_postal_code(self):
        postal_code = self.cleaned_data.get('postal_code', '').strip()
        if not postal_code:
            raise forms.ValidationError('Поле "Почтовый индекс" обязательно для заполнения')
        
        # Проверяем, что почтовый индекс состоит только из цифр
        if not postal_code.isdigit():
            raise forms.ValidationError('Почтовый индекс должен содержать только цифры')
        
        # Проверяем длину почтового индекса
        if len(postal_code) != 6:
            raise forms.ValidationError('Почтовый индекс должен состоять из 6 цифр')
            
        return postal_code
    
    def clean_city(self):
        city = self.cleaned_data.get('city', '').strip()
        if not city:
            raise forms.ValidationError('Поле "Город" обязательно для заполнения')
        return city
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if not phone:
            raise forms.ValidationError('Поле "Телефон" обязательно для заполнения')
        return phone