from django import forms

from .models import Appointment

DATETIME_WIDGET = forms.DateTimeInput(
    attrs={'type': 'datetime-local'},
    format='%Y-%m-%dT%H:%M',
)


class AppointmentForm(forms.ModelForm):
    """Prise de rendez-vous : le patient vient de l'URL, le statut est PENDING."""

    class Meta:
        model = Appointment
        fields = ['doctor', 'appointment_date', 'reason']
        widgets = {'appointment_date': DATETIME_WIDGET}


class AppointmentUpdateForm(forms.ModelForm):
    """Modification par le patient : date et motif uniquement (pas le statut)."""

    class Meta:
        model = Appointment
        fields = ['appointment_date', 'reason']
        widgets = {'appointment_date': DATETIME_WIDGET}

    def clean_appointment_date(self):
        date = self.cleaned_data['appointment_date']
        # Le médecin n'est pas dans le formulaire : la contrainte d'unicité
        # n'est donc pas vérifiée automatiquement, on la contrôle ici.
        conflit = Appointment.objects.filter(
            doctor=self.instance.doctor, appointment_date=date
        ).exclude(pk=self.instance.pk)
        if conflit.exists():
            raise forms.ValidationError(
                "Ce médecin a déjà un rendez-vous à cette date et heure."
            )
        return date