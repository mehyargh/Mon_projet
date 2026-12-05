from django.urls import path

from . import views

urlpatterns = [
    path('', views.ListMedecin.as_view(), name='accueil'),
    path('bonjour/<str:classe>/', views.bonjour, name='bonjour'),
    path('medecins/', views.ListMedecin.as_view(), name='liste_medecins'),
    path('medecins/fbv/', views.ListMedecinFBV, name='liste_medecins_fbv'),
    path('medecins/<int:pk>/', views.DetailMedecin, name='detail_medecin'),
    path('patients/', views.ListPatient.as_view(), name='liste_patients'),
]