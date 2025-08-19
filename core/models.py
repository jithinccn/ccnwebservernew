from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

STATUS_CHOICES = [
    ('SPARE', 'Spare'),
    ('ALLOCATED', 'Allocated'),
    ('IN_USE', 'In Use'),
    ('REPAIR', 'Under Repair'),
]

class Switch(models.Model):
    device_model = models.CharField(max_length=100)
    device_type = models.CharField(max_length=50)
    vendor = models.CharField(max_length=100)
    serial_no = models.CharField(max_length=100, unique=True)
    mac_address = models.CharField(max_length=17, blank=True, null=True)
    location = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SPARE')
    sub_dist = models.CharField(max_length=50, blank=True, null=True)
    invoice_no = models.CharField(max_length=50, blank=True, null=True)
    invoice_date = models.DateField(blank=True, null=True)
    modified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='switch_modified')
    
    def __str__(self):
        return f"{self.device_model} ({self.serial_no})"


class OLT(models.Model):
    device_model = models.CharField(max_length=100)
    device_type = models.CharField(max_length=50)
    vendor = models.CharField(max_length=100)
    serial_no = models.CharField(max_length=100, unique=True)
    location = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SPARE')
    sub_dist = models.CharField(max_length=50, blank=True, null=True)
    invoice_no = models.CharField(max_length=50, blank=True, null=True)
    invoice_date = models.DateField(blank=True, null=True)
    modified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='olt_modified')
   
    
    def __str__(self):
        return f"{self.device_model} ({self.serial_no})"
class PatchCord(models.Model):
    vendor = models.CharField(max_length=100)
    spec_details = models.TextField()
    location = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SPARE')
   

    def __str__(self):
        return f"{self.vendor} - {self.spec_details[:20]}"
 
    # add other fields as needed

    def __str__(self):
        return f"{self.vendor} - {self.spec_details[:20]}"
class SFPModule(models.Model):
    vendor = models.CharField(max_length=100)
    spec_details = models.TextField()
    location = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SPARE')
    

  
    # add other fields as needed

    def __str__(self):
        return f"{self.vendor} - {self.spec_details[:20]}"

class Laptop(models.Model):
    vendor = models.CharField(max_length=100)
    spec_details = models.TextField()
    location = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SPARE')
   # last_edited_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='edited_laptop')
    #last_edited_at = models.DateTimeField(null=True, blank=True)

    # add other fields as needed

    def __str__(self):
        return f"{self.vendor} - {self.spec_details[:20]}"

class Mobile(models.Model):
    vendor = models.CharField(max_length=100)
    spec_details = models.TextField()
    location = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SPARE')
   

    def __str__(self):
        return f"{self.vendor} - {self.spec_details[:20]}"

# Similarly create models for PatchCord, SFPModule, Laptop, Mobile with appropriate fields

