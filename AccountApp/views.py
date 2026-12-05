from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.views.generic import ListView

from .models import Doctor, Patient


# ---------- Partie IV : vues fonctions ----------

def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


def ListMedecinFBV(request):
    """Version fonction de la liste des médecins (partie IV)."""
    doctors = Doctor.objects.prefetch_related('specialties').order_by('username')
    return render(request, 'AccountApp/liste_medecins.html', {'doctors': doctors})


def DetailMedecin(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)  # lève Http404 si absent
    rdvs = doctor.appointment_set.select_related('patient')
    return render(request, 'AccountApp/detail_medecin.html', {
        'doctor': doctor,
        'rdvs': rdvs,
    })


# ---------- Partie V : vues génériques ----------

class ListMedecin(ListView):
    model = Doctor
    template_name = 'AccountApp/liste_medecins.html'
    context_object_name = 'doctors'
    ordering = ['username']


class ListPatient(ListView):
    model = Patient
    template_name = 'AccountApp/liste_patients.html'
    context_object_name = 'patients'
    ordering = ['username']