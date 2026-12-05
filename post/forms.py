from django import forms

from post.models import Post

FILTER_CHOICES = (
    ("normal", "Normal"),
    ("grayscale", "Black & White"),
    ("sepia", "Sepia"),
    ("vintage", "Vintage"),
)


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ("post_file", "caption", "location", "filter_style")
        widgets = {
            "caption": forms.Textarea(
                attrs={"class": "form-control post-form", "rows": 3}
            ),
            "location": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Add location (e.g., Orange, CA)",
                }
            ),
            "filter_style": forms.Select(
                attrs={"class": "form-control"},
                choices=FILTER_CHOICES,
            ),
        }


class CommentForm(forms.Form):
    comment = forms.CharField(
        max_length=300,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )