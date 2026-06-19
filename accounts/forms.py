from django import forms

class CustomSignupForm(forms.Form):
    first_name = forms.CharField(
        max_length=30,
        label='First Name',
        widget=forms.TextInput(attrs={'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=30,
        label='Last Name',
        widget=forms.TextInput(attrs={'placeholder': 'Last Name'})
    )
    phone_number = forms.CharField(
        max_length=20,
        label='Phone Number',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Phone Number'})
    )

    def signup(self, request, user):
        user.first_name = self.cleaned_data['first_name']
        user.username = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.phone_number = self.cleaned_data.get('phone_number', '')
        user.save()
