from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    """Contact form. Saved as a ContactMessage that the owner reads in the admin."""

    # Honeypot: hidden from people (see contact.html) but often filled in by bots.
    # A submission with this field filled is silently discarded.
    website = forms.CharField(
        required=False,
        label='Leave this field empty',
        widget=forms.TextInput(attrs={'autocomplete': 'off', 'tabindex': '-1'}),
    )

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        labels = {'name': 'Your name', 'email': 'Your email'}
        widgets = {
            'name': forms.TextInput(attrs={'autocomplete': 'name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
            'message': forms.Textarea(attrs={'rows': 6}),
        }

    def clean_message(self):
        message = self.cleaned_data['message'].strip()
        if len(message) < 10:
            raise forms.ValidationError('Please write a little more (at least 10 characters).')
        return message

    def is_spam(self):
        return bool(self.cleaned_data.get('website'))
