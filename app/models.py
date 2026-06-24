from django.db import models

# Create your models here.
class Barber(models.Model):
    name = models.CharField(max_length=100)
    active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name
    
class Schedule(models.Model):
    hour = models.TimeField(unique=True)
    
    def __str__(self):
        return self.hour.strftime("%H:%M")


class Reservation (models.Model):
    client_name = models.CharField(max_length = 100)
    client_phone = models.CharField(max_length=20)
    date = models.DateField()
    schedule = models.ForeignKey(Schedule, on_delete=models.PROTECT)
    barber = models.ForeignKey(Barber, on_delete = models.SET_NULL, null = True, blank= True)
    state = models.CharField(max_length=20, default='PENDING')
    receipt_image = models.ImageField(upload_to='receipts/', null=True, blank=True)
    
    class Meta:
        unique_together = ['barber', 'date', 'schedule']
        
        def __str__(self):
            return f"{self.client_name} | {self.date} {self.schedule} | {self.state}"
    
    