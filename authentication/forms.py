from django import forms

from user_profile.models import CustomUser

CHOICES = (
    ("Dog", "Dog"),
    ("Cat", "Cat"),
    ("Hamster", "Hamster"),
    ("Bird", "Bird"),
    ("Fish", "Fish"),
    ("Reptile", "Reptile"),
    ("Others", "Others"),
)


class SignUpForm(forms.Form):
    display_name = forms.CharField(max_length=40)
    pet_type = forms.ChoiceField(
        choices=CHOICES,
        widget=forms.Select(attrs={"class": "form-control choice"}),
    )
    username = forms.CharField(max_length=40)
    bio = forms.CharField(widget=forms.Textarea)
    email = forms.EmailField(max_length=254)
    password = forms.CharField(widget=forms.PasswordInput)

    def clean_username(self):
        username = (self.cleaned_data.get("username") or "").strip()
        if CustomUser.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Username already exists")
        return username


class LoginForm(forms.Form):
    username = forms.CharField(max_length=254)
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "your-custom-class"})
    )