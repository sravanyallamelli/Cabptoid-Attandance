from django.db import models

class User(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('staff', 'Staff')
    ]
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ]
    mobile = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(blank=True, null=True)
    designation = models.CharField(max_length=255, blank=True, null=True)
    department = models.CharField(max_length=255, blank=True, null=True)
    join_date = models.DateField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='staff')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    salary = models.FloatField(default=0)
    total_leaves = models.IntegerField(default=20)
    password = models.CharField(max_length=255, default='admin123')

    def __str__(self):
        return f"{self.name} ({self.mobile})"

class Attendance(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendances')
    type = models.CharField(max_length=50) # 'IN' or 'OUT'
    timestamp = models.DateTimeField(auto_now_add=True)
    lat = models.FloatField(blank=True, null=True)
    lng = models.FloatField(blank=True, null=True)
    photo = models.TextField(blank=True, null=True) # Could be URL or base64

class Leave(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='leaves')
    type = models.CharField(max_length=50)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(blank=True, null=True)
    attachment = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

class Holiday(models.Model):
    date = models.DateField(unique=True)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=50, default='public')

class Payslip(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payslips')
    month = models.CharField(max_length=20)
    year = models.IntegerField()
    pdf_url = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
