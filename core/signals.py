# core/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import TourConsultation, Employee

@receiver(post_save, sender=TourConsultation)
def update_employee_count(sender, instance, created, **kwargs):
    if created and instance.emp_id:
        emp = Employee.objects.filter(pk=instance.emp_id).first()
        if emp:
            emp.count_consultation = TourConsultation.objects.filter(emp=emp).count()
            emp.save(update_fields=["count_consultation"])
