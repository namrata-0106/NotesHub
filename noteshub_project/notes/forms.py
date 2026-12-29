from django import forms
from django.contrib.auth.models import User

from .models import notes


class RegisterForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
        ]


class NoteForm(forms.ModelForm):

    class Meta:
        model = notes

        fields = [
            "title",
            "description",
            "college",
            "course",
            "semester",
            "subject",
            "unit",
            "price",
            "pdf_file",
        ]

        widgets = {
            "description": forms.Textarea(
                attrs={"rows": 5}
            )
        }