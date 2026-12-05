from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Appointment(models.Model):

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'En attente'
        CONFIRMED = 'CONFIRMED', 'Confirmé'
        CANCELLED = 'CANCELLED', 'Annulé'

    doctor = models.ForeignKey('AccountApp.Doctor', on_delete=models.CASCADE)
    patient = models.ForeignKey('AccountApp.Patient', on_delete=models.CASCADE)
    appointment_date = models.DateTimeField()
    reason = models.TextField()
    prescription = models.FileField(
        upload_to='prescriptions/',
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf'],
                message="Seuls les fichiers PDF sont autorisés.",
            )
        ],
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    duration_minutes = models.PositiveIntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['appointment_date']
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unique_doctor_appointment_date',
                violation_error_message="Ce médecin a déjà un rendez-vous à cette date et heure.",
            )
        ]

    def clean(self):
        """La date doit être future, mais seulement à la création
        ou si la date a été modifiée (un RDV passé reste modifiable)."""
        if not self.appointment_date:
            return
        date_changed = self._state.adding or not Appointment.objects.filter(
            pk=self.pk,
            appointment_date=self.appointment_date,
        ).exists()
        if date_changed and self.appointment_date <= timezone.now():
            raise ValidationError({
                'appointment_date': "La date du rendez-vous doit être dans le futur."
            })

    def __str__(self):
        date = timezone.localtime(self.appointment_date) if self.appointment_date else ''
        return f"{self.patient} - {self.doctor} - {date:%d/%m/%Y %H:%M}" if date else "Rendez-vous"

    def get_absolute_url(self):
        return reverse('rdv_detail', args=[self.pk])