from django.urls import path, include
from django.contrib.auth.decorators import login_required
from django.views.generic import RedirectView
from .views import (
    home, connexion, inscription, deconnexion,
    mon_profil, parametres_compte, contact,
    formation, accessoires, reparation, logiciel,
    edit_message, delete_message, publications, publication_detail,
    ServiceListView, ServiceDetailView, ServiceCreateView, ServiceUpdateView, ServiceDeleteView
)

urlpatterns = [
    # Page d'accueil
    path('', home, name="home"),
    
    # Authentification
    path('connexion/', connexion, name="connexion"),
    path('inscription/', inscription, name="inscription"),
    path('deconnexion/', deconnexion, name="deconnexion"),
    
    # Pages protégées
    path('mon-profil/', login_required(mon_profil), name="mon_profil"),
    path('parametres/', login_required(parametres_compte), name="parametres"),
    path('contact/', login_required(contact), name="contact"),
    path('messages/<int:pk>/modifier/', login_required(edit_message), name="edit_message"),
    path('messages/<int:pk>/supprimer/', login_required(delete_message), name="delete_message"),
    
    # Pages publiques
    path('publications/', publications, name="publications"),
    path('publications/<int:pk>/', publication_detail, name="publication-detail"),
    
    # Redirections pour compatibilité
    path('service/', RedirectView.as_view(pattern_name='service_list', permanent=False), name='service'),
    
    # URLs pour les catégories de services (accessibles à tous)
    path('formation/', formation, name="formation"),
    path('accessoires/', accessoires, name="accessoires"),
    path('reparation/', reparation, name="reparation"),
    path('logiciel/', logiciel, name="logiciel"),
    
    # URLs pour la gestion des services
    path('services/', ServiceListView.as_view(), name='service_list'),
    path('services/ajouter/', login_required(ServiceCreateView.as_view()), name='service_create'),
    path('services/<slug:slug>/', ServiceDetailView.as_view(), name='service_detail'),
    path('services/<slug:slug>/modifier/', login_required(ServiceUpdateView.as_view()), name='service_update'),
    path('services/<slug:slug>/supprimer/', login_required(ServiceDeleteView.as_view()), name='service_delete'),
]
