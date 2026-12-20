
# accounts/forms.py

from django import forms
from .models import Staff


class StaffInlineForm(forms.ModelForm):
    """
    Form that allows staff passwords to be entered securely and hashed
    in a single step on the hotel details page.
    """
    raw_password = forms.CharField(
        label="Password",
        required=False,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter password...',
            'autocomplete': 'new-password'
        }),
        help_text="Required for new staff accounts. Leave blank if you do not wish to change the existing password."
    )

    class Meta:
        model = Staff
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 'raw_password', 'is_active')

    def clean(self):
        cleaned_data = super().clean()
        raw_password = cleaned_data.get("raw_password")

        # Password cannot be left blank when creating a new user.
        if not self.instance.pk and not raw_password:
            self.add_error('raw_password', 'A password is required when creating a new staff account.')

        return cleaned_data

    def save(self, commit=True):
        staff = super().save(commit=False)
        raw_password = self.cleaned_data.get("raw_password")

        if raw_password:
            staff.set_password(raw_password)

        if commit:
            staff.save()
        return staff
