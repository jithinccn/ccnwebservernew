from django import forms
from .models import Switch, OLT,PatchCord,SFPModule,Laptop

class InventoryForm(forms.ModelForm):
    class Meta:
        model = Switch  # or InventoryItem if you have that model defined
        fields = '__all__'

class SwitchForm(forms.ModelForm):
    class Meta:
        model = Switch
        fields = ['device_model', 'vendor', 'serial_no', 'location', 'status']  # your fields

class OLTForm(forms.ModelForm):
    class Meta:
        model = OLT
        fields = ['device_model', 'vendor', 'serial_no', 'location', 'status']

class PatchCordForm(forms.ModelForm):
    class Meta:
        model = PatchCord
        fields = ['spec_details', 'vendor', 'location', 'status']

# Add other forms similarly...


"""""
class AdminInventoryRequestForm(forms.ModelForm):
    inventory_item = forms.ChoiceField(
        choices=[],
        required=False,
        label="Allocate Inventory Item (SPARE)"
    )

    class Meta:
        model = InventoryRequest
        fields = ['device', 'device_type', 'count', 'location', 'sub_dist', 'reason', 'status']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        spare_switches = Switch.objects.filter(status='SPARE')
        spare_olts = OLT.objects.filter(status='SPARE')

        choices = [('', '--- Select Spare Item ---')]
        choices += [(f'switch-{item.id}', f'Switch: {item.device_model} ({item.device_type}) - SN: {item.serial_no}') for item in spare_switches]
        choices += [(f'olt-{item.id}', f'OLT: {item.device_model} ({item.device_type}) - SN: {item.serial_no}') for item in spare_olts]

        self.fields['inventory_item'].choices = choices
"""