from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView,
)

from AccountApp.models import Patient

from .forms import AppointmentForm, AppointmentUpdateForm
from .models import Appointment

# Correspondance entre le segment d'URL et la valeur stockée en base
STATUTS = {
    'en-attente': Appointment.Status.PENDING,
    'confirme': Appointment.Status.CONFIRMED,
    'annule': Appointment.Status.CANCELLED,
}


# ---------- Partie IV : vues fonctions ----------

def rdv_par_statut(request, status):
    rdvs = Appointment.objects.filter(status=STATUTS[status]).select_related('doctor', 'patient')
    return render(request, 'AppointmentApp/liste_rdv.html', {
        'rdvs': rdvs,
        'titre': f"Rendez-vous : {Appointment.Status(STATUTS[status]).label}",
    })


def DetailRdv(request, patient_id, rdv_id):
    # 404 si le rendez-vous n'existe pas OU n'appartient pas à ce patient
    rdv = get_object_or_404(Appointment, pk=rdv_id, patient_id=patient_id)
    return render(request, 'AppointmentApp/detail_rdv.html', {'rdv': rdv})


def MesRdv(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    rdvs = Appointment.objects.filter(patient=patient).order_by('appointment_date')
    return render(request, 'AppointmentApp/mes_rdv.html', {
        'patient': patient,
        'rdvs': rdvs,
    })


# ---------- Partie V : vues génériques ----------

class ListRdv(ListView):
    model = Appointment
    template_name = 'AppointmentApp/liste_rdv.html'
    context_object_name = 'rdvs'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titre'] = "Tous les rendez-vous"
        return context


class RdvDetail(DetailView):
    model = Appointment
    template_name = 'AppointmentApp/rdv_detail.html'
    context_object_name = 'rdv'


class PrendreRdv(CreateView):
    form_class = AppointmentForm
    template_name = 'AppointmentApp/rdv_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_id'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.patient = self.patient  # statut = PENDING par défaut
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = self.patient
        context['titre'] = "Prendre un rendez-vous"
        return context

    def get_success_url(self):
        return reverse('mes_rdv', args=[self.patient.pk])


class UpdateRdv(UpdateView):
    form_class = AppointmentUpdateForm
    template_name = 'AppointmentApp/rdv_form.html'

    def get_queryset(self):
        # Modifiable uniquement tant que « En attente », et seulement par son patient
        return Appointment.objects.filter(
            status=Appointment.Status.PENDING,
            patient_id=self.kwargs['patient_id'],
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = self.object.patient
        context['titre'] = "Modifier le rendez-vous"
        return context

    def get_success_url(self):
        return reverse('mes_rdv', args=[self.object.patient_id])


@require_POST
def annuler_rdv(request, patient_id, pk):
    rdv = get_object_or_404(Appointment, pk=pk, patient_id=patient_id)
    rdv.status = Appointment.Status.CANCELLED
    rdv.save(update_fields=['status', 'updated_at'])  # save() n'appelle pas clean()
    return redirect('mes_rdv', patient_id=patient_id)


class DeleteRdv(DeleteView):
    template_name = 'AppointmentApp/rdv_confirm_delete.html'
    context_object_name = 'rdv'
    success_url = reverse_lazy('liste_patients')

    def get_queryset(self):
        return Appointment.objects.filter(patient_id=self.kwargs['patient_id'])