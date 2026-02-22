from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import datetime

class Book(models.Model):
    # लोकेशनसाठी काही ठराविक पर्याय (ऐच्छिक - तुला हवे असल्यास वापर)
    LOCATION_CHOICES = [
        ('Pune', 'Pune'),
        ('Mumbai', 'Mumbai'),
        ('Nashik', 'Nashik'),
        ('Nagpur', 'Nagpur'),
        ('Chh. Sambhajinagar', 'Chh. Sambhajinagar'),
        ('Other', 'Other'),
    ]

    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    description = models.TextField()
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_books')
    is_available = models.BooleanField(default=True)
    image = models.ImageField(upload_to='book_covers/', null=True, blank=True)
    
    # नवीन लोकेशन फील्ड ॲड केले आहे
    location = models.CharField(
        max_length=100, 
        choices=LOCATION_CHOICES, # पर्याय हवे असतील तर
        default='Pune'
    )

    def __str__(self):
        return f"{self.title} ({self.location})"

class ExchangeRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Returned', 'Returned'),
    ]
    
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requests_made')
    borrower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrowed_items')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    requested_at = models.DateTimeField(auto_now_add=True)
    
    duration_days = models.IntegerField(default=7) 
    approved_at = models.DateTimeField(null=True, blank=True) 

    def get_due_date(self):
        if self.approved_at:
            return self.approved_at + timezone.timedelta(days=self.duration_days)
        return None

    def days_remaining(self):
        if self.status == 'Approved' and self.approved_at:
            due_date = self.get_due_date()
            today = timezone.now()
            
            if today < due_date:
                diff = due_date - today
                if diff.days == 0:
                    return "Due Today"
                return f"{diff.days} Days Left"
            else:
                overdue = (today - due_date).days
                if overdue == 0:
                    return "Due Today"
                return f"{overdue} Days Overdue"
        return "-"

    def get_penalty(self):
        if self.status == 'Approved' and self.approved_at:
            due_date = self.get_due_date()
            if timezone.now() > due_date:
                overdue_days = (timezone.now() - due_date).days
                return overdue_days * 10 
        return 0

    def __str__(self):
        return f"{self.borrower.username} requested {self.book.title}"

class Message(models.Model):
    request = models.ForeignKey('ExchangeRequest', on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']