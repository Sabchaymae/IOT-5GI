# DHT/forms.py
from django import forms
from django.contrib.auth.models import User

class SignupForm(forms.ModelForm):
    # On ajoute le champ de sélection du rôle
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('technicien', 'Technicien (Niveau 1)'),
        ('responsable', 'Responsable (Niveau 2)'),
        ('direction', 'Direction (Niveau 3)'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES, required=True, label="Votre rôle")

    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user