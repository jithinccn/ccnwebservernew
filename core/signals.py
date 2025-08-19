"""from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import InventoryRequest

@receiver(post_save, sender=InventoryRequest)
def notify_new_inventory_request(sender, instance, created, **kwargs):
    if created:
        print(f"New inventory request by {instance.requested_by} for device {instance.device}")
"""