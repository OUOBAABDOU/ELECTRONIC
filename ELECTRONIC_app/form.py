from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import Profil, ContactMessage, Service, MediaFile

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Email')
    first_name = forms.CharField(required=True, label='Prénom')
    last_name = forms.CharField(required=True, label='Nom')
    password1 = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )
    password2 = forms.CharField(
        label="Password confirmation",
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        strip=False,
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user

class RegisterForm(UserCreationForm):
    email = forms.EmailField(label="adresse email", required=True)
    first_name = forms.CharField(label="Prénom", required=True)
    last_name = forms.CharField(label="Nom", required=True)
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField(required=True, label='Email')
    first_name = forms.CharField(required=True, label='Prénom')
    last_name = forms.CharField(required=True, label='Nom')

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profil
        fields = ['bio', 'phone', 'address', 'city', 'country', 'postal_code', 'profile_picture']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Parlez-nous un peu de vous...'}),
            'address': forms.Textarea(attrs={'rows': 2}),
        }
        labels = {
            'bio': 'Biographie',
            'phone': 'Téléphone',
            'address': 'Adresse',
            'city': 'Ville',
            'country': 'Pays',
            'postal_code': 'Code postal',
            'profile_picture': 'Photo de profil'
        }


class ContactMessageForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['subject', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 5}),
        }
        labels = {
            'subject': 'Sujet',
            'message': 'Message',
        }


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = [
            'title', 'description', 'content', 'service_type', 
            'price', 'duration', 'is_active'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'content': forms.Textarea(attrs={'rows': 5, 'class': 'ckeditor'}),
            'price': forms.NumberInput(attrs={'step': '0.01'}),
        }
        labels = {
            'title': 'Titre du service',
            'description': 'Description courte',
            'content': 'Contenu détaillé',
            'service_type': 'Type de service',
            'price': 'Prix (FCFA)',
            'duration': 'Durée',
            'is_active': 'Actif',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})
        self.fields['is_active'].widget.attrs.update({'class': 'form-check-input'})


# Formulaire pour les fichiers multimédias
class MediaFileForm(forms.ModelForm):
    class Meta:
        model = MediaFile
        fields = ['file', 'media_type', 'caption', 'is_featured']
        widgets = {
            'caption': forms.TextInput(attrs={'placeholder': 'Description du fichier'}),
        }
        labels = {
            'file': 'Fichier',
            'media_type': 'Type de média',
            'caption': 'Légende',
            'is_featured': 'Mettre en avant',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})
        self.fields['is_featured'].widget.attrs.update({'class': 'form-check-input'})


# Création du formset pour les fichiers multimédias
MediaFileFormSet = forms.inlineformset_factory(
    parent_model=Service,
    model=MediaFile,
    form=MediaFileForm,
    extra=1,
    can_delete=True,
    min_num=0,
    validate_min=False,
    max_num=10,
    validate_max=True,
    fields=['file', 'media_type', 'caption', 'is_featured']
)
