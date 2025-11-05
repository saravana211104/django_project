from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Expense(models.Model):
    PAYMENT_CHOICES = [
        ('Cash', 'Cash'),
        ('Card', 'Card'),
        ('UPI', 'UPI'),
        ('Other', 'Other')
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True, null=True)
    payment_mode = models.CharField(max_length=50, choices=PAYMENT_CHOICES)
    location = models.CharField(max_length=200, blank=True, null=True)
    merchant_name = models.CharField(max_length=200, blank=True, null=True)

    def __str__(self):
        return f"{self.category} - {self.amount}"
