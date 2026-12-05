from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models
from django.utils import timezone

# Validateur : exactement 8 chiffres (phone, CIN)
digits8_validator = RegexValidator(
    regex=r'^\d{8}$',
    message="Doit contenir exactement 8 chiffres.",
)


def validate_past_date(value):
    """La date de naissance doit être antérieure à la date du jour."""
    if value >= timezone.localdate():
        raise ValidationError("La date doit être antérieure à la date d'aujourd'hui.")


class User(AbstractUser):
    """Modèle utilisateur personnalisé : point d'extension du projet."""
    pass


class Specialty(models.Model):
    name = models.CharField(max_length=50)

    class Meta:
        verbose_name = "Specialty"
        verbose_name_plural = "Specialties"

    def __str__(self):
        return self.name


class Doctor(User):
    license_number = models.CharField(
        max_length=6,
        unique=True,
        validators=[MinLengthValidator(6)],
    )
    phone = models.CharField(max_length=8, validators=[digits8_validator])
    specialties = models.ManyToManyField(Specialty, related_name='doctors')

    class Meta:
        verbose_name = "Doctor"
        verbose_name_plural = "Doctors"

    def __str__(self):
        return self.get_full_name() or self.username


class Patient(User):
    national_id = models.CharField(
        max_length=8,
        unique=True,
        validators=[digits8_validator],
    )
    phone = models.CharField(max_length=8, validators=[digits8_validator])
    birth_date = models.DateField(validators=[validate_past_date])

    class Meta:
        verbose_name = "Patient"
        verbose_name_plural = "Patients"

    def __str__(self):
        return self.get_full_name() or self.username