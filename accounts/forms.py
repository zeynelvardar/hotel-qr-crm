# accounts/forms.py

from django import forms
from .models import Staff


class StaffInlineForm(forms.ModelForm):
    """
    Otel detay sayfasında personelin şifresini tek seferde 
    güvenli ve hash'lenmiş şekilde girmeyi sağlayan form.
    """
    raw_password = forms.CharField(
        label="Parola",
        required=False,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Parola girin...',
            'autocomplete': 'new-password'
        }),
        help_text="Yeni personel için zorunludur. Değiştirmek istemiyorsanız boş bırakın."
    )

    class Meta:
        model = Staff
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 'raw_password', 'is_active')

    def clean(self):
        cleaned_data = super().clean()
        raw_password = cleaned_data.get("raw_password")

        # Yeni oluşturulan kullanıcıda parola boş bırakılamaz
        if not self.instance.pk and not raw_password:
            self.add_error('raw_password', 'Yeni personel oluştururken parola zorunludur.')

        return cleaned_data

    def save(self, commit=True):
        staff = super().save(commit=False)
        raw_password = self.cleaned_data.get("raw_password")

        if raw_password:
            staff.set_password(raw_password)

        if commit:
            staff.save()
        return staff