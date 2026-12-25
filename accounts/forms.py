from django import forms
from .models import User


class ProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = ['first_name','last_name','phone','city','avatar','bio',]

    def clean_phone(self):
        phone = self.cleaned_data['phone']

        if phone and (not phone.startswith('+998') or len(phone) != 13):
            raise forms.ValidationError('Рақам бояд бо +998 оғоз шавад ва 13 аломат дошта бошад.')

        return phone