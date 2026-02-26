from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

class Profile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('technician', 'Technician'),
        ('owner', 'Machine Owner'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    avatar = models.ImageField(upload_to='users/', default='users/default.png')

    def __str__(self):
        return f"{self.user.username} ({self.role})"
    
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance, role="owner")


class Machine(models.Model):
    STATUS_CHOICES = [
        ('Healthy', 'Healthy'),
        ('Warning', 'Warning'),
        ('Critical', 'Critical'),
    ]
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_machines')
    name = models.CharField(max_length=100)
    serial_number = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Healthy')
    usage_hours = models.IntegerField(default=0)
    max_threshold = models.IntegerField(default=1000) 
    last_service = models.DateField(auto_now=True)
    image = models.ImageField(upload_to='machines/', default='machines/default.png')
    def __str__(self):
        return self.name

class Maintenance(models.Model):
    machine = models.ForeignKey(Machine, on_delete=models.CASCADE, related_name='logs')
    scheduled_date = models.DateField()
    service_date = models.DateTimeField(null=True, blank=True)
    description = models.TextField()
    technician = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    def __str__(self):
        return f"Service for {self.machine.name} on {self.service_date.date()}"
   




class Issue(models.Model):
    machine = models.ForeignKey(Machine, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    description = models.TextField()
    image = models.ImageField(upload_to='issues/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Issue for {self.machine.name} by {self.user.username}"