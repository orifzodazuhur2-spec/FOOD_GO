from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']

        labels = {
            'rating': 'Баҳо',
            'text': 'Шарҳи шумо',
        }

        widgets = {
            'rating': forms.Select(),
            'text': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Назари худро нависед...',
            }),
        }

    def clean_text(self):
        text = self.cleaned_data['text']

        if len(text) < 10:
            raise forms.ValidationError(
                'Шарҳ бояд на камтар аз 10 аломат дошта бошад.'
            )

        return text