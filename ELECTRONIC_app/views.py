from django.http import HttpResponse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.forms import inlineformset_factory
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib.auth.models import User
from .models import Profil, ContactMessage, Publication, ActivityLog, Service, MediaFile
from .form import CustomUserCreationForm, UserUpdateForm, ProfileUpdateForm, ContactMessageForm, ServiceForm, MediaFileForm, MediaFileFormSet

def log_activity(user, action):
    ActivityLog.objects.create(
        user=user if getattr(user, "is_authenticated", False) else None,
        action=action,
    )

# Create your views here.

def home(request):
    """Vue de la page d'accueil accessible à tous les visiteurs"""
    try:
        # Récupération des 3 dernières publications publiées
        publications = Publication.objects.filter(
            is_published=True
        ).select_related('author').order_by('-created_at')[:3]
    except Exception as e:
        publications = []
        print(f"Erreur lors du chargement des publications: {e}")
    
    context = {
        'current_date': timezone.now(),
        'publications': publications,
        'user_authenticated': request.user.is_authenticated,
        'services': [
            {
                'titre': 'Formation',
                'description': 'Des formations complètes en électronique pour tous niveaux',
                'icone': 'fa-graduation-cap',
                'lien': 'formation'
            },
            {
                'titre': 'Réparation',
                'description': 'Service professionnel de réparation électronique',
                'icone': 'fa-tools',
                'lien': 'reparation'
            },
            {
                'titre': 'Logiciels',
                'description': 'Outils et logiciels pour l\'électronique',
                'icone': 'fa-laptop-code',
                'lien': 'logiciel'
            }
        ]
    }
    return render(request, 'accueil.html', context)

def connexion(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            log_activity(user, "Connexion")
            return redirect('home')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    return render(request, 'connexion.html')

def deconnexion(request):
    log_activity(request.user, "Déconnexion")
    logout(request)
    return redirect('connexion')

def inscription(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True  # Activer le compte immédiatement
            user.save()
            
            # Connecter automatiquement l'utilisateur après l'inscription
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                log_activity(user, "Inscription")
                messages.success(request, 'Inscription réussie ! Vous êtes maintenant connecté.')
                return redirect('home')
    else:
        form = CustomUserCreationForm()
    
    # Si le formulaire n'est pas valide, afficher les erreurs
    for field, errors in form.errors.items():
        for error in errors:
            messages.error(request, f"{field}: {error}")
            
    return render(request, 'inscription.html', {'form': form})

@login_required
def service(request):
    """Redirige vers la liste complète des services"""
    return redirect('service_list')

@login_required
def formation(request):
    """Affiche les services de type formation"""
    services = Service.objects.filter(service_type='formation', is_active=True).order_by('title')
    return render(request, 'services/category.html', {
        'services': services,
        'category_name': 'Formations',
        'category_description': 'Découvrez nos formations en électronique pour tous les niveaux',
    })

@login_required
def contact(request):
    if request.method == 'POST':
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            contact_message = form.save(commit=False)
            contact_message.user = request.user
            contact_message.name = request.user.get_full_name() or request.user.username
            contact_message.email = request.user.email
            contact_message.save()
            log_activity(request.user, "Nouveau message de contact")
            messages.success(request, "Votre message a été envoyé.")
            return redirect('contact')
    else:
        form = ContactMessageForm()

    user_messages = ContactMessage.objects.filter(user=request.user).order_by('-created_at')

    context = {
        'form': form,
        'user_messages': user_messages,
    }
    return render(request, 'contact.html', context)

def accessoires(request):
    """Affiche les accessoires électroniques"""
    services = Service.objects.filter(service_type='accessoire', is_active=True).order_by('title')
    return render(request, 'services/category.html', {
        'services': services,
        'category_name': 'Accessoires',
        'category_description': 'Découvrez notre sélection d\'accessoires électroniques',
    })

def logiciel(request):
    """Affiche les services liés aux logiciels"""
    services = Service.objects.filter(service_type='logiciel', is_active=True).order_by('title')
    return render(request, 'services/category.html', {
        'services': services,
        'category_name': 'Logiciels',
        'category_description': 'Découvrez nos solutions logicielles pour l\'électronique',
    })

def reparation(request):
    """Affiche les services de réparation"""
    services = Service.objects.filter(service_type='reparation', is_active=True).order_by('title')
    return render(request, 'services/category.html', {
        'services': services,
        'category_name': 'Réparations',
        'category_description': 'Nos services de réparation pour vos appareils électroniques',
    })

@login_required
def mon_profil(request):
    user = request.user
    profile, _ = Profil.objects.get_or_create(user=user)
    
    context = {
        'profile': profile,
        'user': user,
        'join_date': user.date_joined.strftime("%d %B %Y"),
        'last_login': user.last_login.strftime("%d %B %Y à %H:%M") if user.last_login else "Jamais"
    }
    return render(request, 'profil/mon_profil.html', context)

@login_required
def parametres_compte(request):
    profile, _ = Profil.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile,
        )
        password_form = PasswordChangeForm(request.user, request.POST)
        
        if 'update_profile' in request.POST:
            if user_form.is_valid() and profile_form.is_valid():
                user_form.save()
                profile_form.save()
                log_activity(request.user, "Mise à jour du profil")
                messages.success(request, 'Votre profil a été mis à jour avec succès !')
                return redirect('mon_profil')
        
        elif 'change_password' in request.POST:
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                log_activity(request.user, "Changement de mot de passe")
                messages.success(request, 'Votre mot de passe a été mis à jour avec succès !')
                return redirect('parametres')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)
        password_form = PasswordChangeForm(request.user)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'password_form': password_form,
    }
    return render(request, 'profil/parametres.html', context)

@login_required
def edit_message(request, pk):
    message_obj = get_object_or_404(ContactMessage, pk=pk)

    if not (message_obj.user == request.user or request.user.is_staff):
        messages.error(request, "Vous n'avez pas l'autorisation de modifier ce message.")
        return redirect('contact')

    if request.method == 'POST':
        form = ContactMessageForm(request.POST, instance=message_obj)
        if form.is_valid():
            form.save()
            log_activity(request.user, "Modification d'un message de contact")
            messages.success(request, "Le message a été modifié.")
            return redirect('contact')
    else:
        form = ContactMessageForm(instance=message_obj)

    context = {
        'form': form,
        'message_obj': message_obj,
    }
    return render(request, 'edit_message.html', context)

@login_required
def delete_message(request, pk):
    message_obj = get_object_or_404(ContactMessage, pk=pk)

    if not (message_obj.user == request.user or request.user.is_staff):
        messages.error(request, "Vous n'avez pas l'autorisation de supprimer ce message.")
        return redirect('contact')

    if request.method == 'POST':
        message_obj.delete()
        log_activity(request.user, "Suppression d'un message de contact")
        messages.success(request, "Le message a été supprimé.")

    return redirect('contact')

def publications(request):
    publications_list = Publication.objects.filter(is_published=True).order_by('-created_at')
    context = {
        'publications': publications_list,
    }
    return render(request, 'publications.html', context)

def publication_detail(request, pk):
    """Vue pour afficher le détail d'une publication"""
    publication = get_object_or_404(Publication, pk=pk, is_published=True)
    context = {
        'publication': publication,
    }
    return render(request, 'publication_detail.html', context)

# Vues pour la gestion des services
class ServiceListView(ListView):
    model = Service
    template_name = 'services/service_list.html'
    context_object_name = 'services'
    
    def get_queryset(self):
        # Récupérer uniquement les services actifs et les trier par date de création
        return Service.objects.filter(is_active=True).order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        services = self.get_queryset()
        
        # Créer un dictionnaire pour stocker les services par type
        services_by_type = {}
        
        # Récupérer tous les types de services uniques
        service_types = Service.TYPE_CHOICES
        
        # Initialiser les listes vides pour chaque type de service
        for type_code, type_name in service_types:
            services_by_type[type_code] = services.filter(service_type=type_code, is_active=True)
        
        # Ajouter les services au contexte
        context['services_by_type'] = services_by_type
        
        # Ajouter les types de services pour l'affichage
        context['service_types'] = dict(service_types)
        
        # Debug: afficher le nombre de services par type
        print("Services par type:")
        for type_code, services_list in services_by_type.items():
            print(f"- {type_code}: {services_list.count()} services")
        print(f"Total des services actifs: {services.count()}")
        
        return context

class ServiceDetailView(DetailView):
    model = Service
    template_name = 'services/service_detail.html'
    context_object_name = 'service'
    slug_url_kwarg = 'slug'
    
    def get_queryset(self):
        return Service.objects.filter(is_active=True)

class ServiceCreateView(LoginRequiredMixin, CreateView):
    model = Service
    form_class = ServiceForm
    template_name = 'services/service_form.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = MediaFileFormSet(self.request.POST, self.request.FILES)
        else:
            context['formset'] = MediaFileFormSet()
        return context
    
    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        if formset.is_valid():
            self.object = form.save(commit=False)
            self.object.save()
            formset.instance = self.object
            formset.save()
            messages.success(self.request, 'Le service a été créé avec succès.')
            return redirect('service_detail', slug=self.object.slug)
        else:
            return self.render_to_response(self.get_context_data(form=form))
    
    def get_success_url(self):
        return reverse_lazy('service_detail', kwargs={'slug': self.object.slug})

class ServiceUpdateView(LoginRequiredMixin, UpdateView):
    model = Service
    form_class = ServiceForm
    template_name = 'services/service_form.html'
    slug_url_kwarg = 'slug'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = MediaFileFormSet(
                self.request.POST, 
                self.request.FILES, 
                instance=self.object,
                prefix='media'
            )
        else:
            context['formset'] = MediaFileFormSet(
                instance=self.object,
                prefix='media'
            )
        return context
    
    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        if formset.is_valid():
            self.object = form.save()
            formset.instance = self.object
            formset.save()
            messages.success(self.request, 'Le service a été mis à jour avec succès.')
            return redirect('service_detail', slug=self.object.slug)
        else:
            return self.render_to_response(self.get_context_data(form=form))
    
    def get_success_url(self):
        return reverse_lazy('service_detail', kwargs={'slug': self.object.slug})


class ServiceDeleteView(LoginRequiredMixin, DeleteView):
    model = Service
    template_name = 'services/service_confirm_delete.html'
    slug_url_kwarg = 'slug'
    success_url = reverse_lazy('service_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Le service a été supprimé avec succès.')
        return super().delete(request, *args, **kwargs)