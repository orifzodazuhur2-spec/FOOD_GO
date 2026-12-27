from django import forms
from .models import Order


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['address', 'phone', 'comment']

        labels = {
            'address': 'Суроғаи расонидан',
            'phone': 'Рақами телефон',
            'comment': 'Шарҳ',
        }

        widgets = {
            'address': forms.TextInput(attrs={
                'placeholder': 'Суроғаи худро нависед'
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': '+992XXXXXXXXX'
            }),
            'comment': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Шарҳи иловагӣ'
            }),
        }

    def clean_phone(self):
        phone = self.cleaned_data['phone']

        if not phone.startswith('+998') or len(phone) != 13:
            raise forms.ValidationError(
                'Рақами телефон бояд бо +992 оғоз шуда, 13 аломат дошта бошад.'
            )

        return phone