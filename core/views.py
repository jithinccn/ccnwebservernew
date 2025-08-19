import os
import logging
import openpyxl
from itertools import chain
from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout as django_logout
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.cache import never_cache
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from .models import Switch, OLT, PatchCord, SFPModule, Laptop, Mobile
from .forms import InventoryForm, SwitchForm,OLTForm,PatchCordForm

logger = logging.getLogger('inventory')

def is_admin(user):
    return user.is_superuser or user.is_staff

@login_required
@user_passes_test(is_admin)
def user_management(request):
    users = User.objects.all()
    return render(request, 'user_management.html', {'users': users})

@login_required
@user_passes_test(is_admin)
def add_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        is_staff = 'is_staff' in request.POST
        is_superuser = 'is_superuser' in request.POST

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
        else:
            User.objects.create(
                username=username,
                email=email,
                password=make_password(password),
                is_staff=is_staff,
                is_superuser=is_superuser
            )
            messages.success(request, "User created successfully.")
            return redirect('user_management')
    return render(request, 'add_user.html')

@login_required
@user_passes_test(is_admin)
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.is_superuser:
        messages.error(request, "You cannot delete a superuser.")
    else:
        user.delete()
        messages.success(request, "User deleted successfully.")
    return redirect('user_management')

@login_required
@user_passes_test(is_admin)
def reset_password(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        new_password = request.POST.get("new_password")
        user.set_password(new_password)
        user.save()
        messages.success(request, "Password reset successfully.")
        return redirect('user_management')
    return render(request, 'reset_password.html', {'user': user})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')

    return render(request, 'login.html')

def logout_view(request):
    django_logout(request)
    request.session.flush()
    return redirect('login')

@login_required
def dashboard(request):
    total_items = (
        Switch.objects.count() +
        OLT.objects.count() +
        PatchCord.objects.count() +
        SFPModule.objects.count() +
        Laptop.objects.count() +
        Mobile.objects.count()
    )

    device_type_counts = Switch.objects.values('device_type').annotate(count=Count('id'))

    context = {
        'total_items': total_items,
        'device_type_counts': device_type_counts,
    }
    return render(request, 'dashboard.html', context)

@login_required
@never_cache
def inventory_view(request):
    # Get selected type from GET (default 'switch')
    selected_type = request.GET.get('type', 'switch').lower()
    selected_item_id = request.GET.get('item_id')
    search_query = request.GET.get('search', '').strip()

    # Map inventory types to their querysets
    queryset_map = {
        'switch': Switch.objects.all(),
        'olt': OLT.objects.all(),
        'patchcord': PatchCord.objects.all(),
        'sfp': SFPModule.objects.all(),
        'laptop': Laptop.objects.all(),
        'mobile': Mobile.objects.all(),
    }

    items = queryset_map.get(selected_type, Switch.objects.all())

    # Filter items if search query exists
    if search_query:
        if selected_type == 'switch':
            items = items.filter(
                Q(device_model__icontains=search_query) |
                Q(vendor__icontains=search_query) |
                Q(serial_no__icontains=search_query) |
                Q(location__icontains=search_query)
            )
        elif selected_type == 'olt':
            items = items.filter(
                Q(device_model__icontains=search_query) |
                Q(vendor__icontains=search_query) |
                Q(serial_no__icontains=search_query) |
                Q(location__icontains=search_query)
            )
        elif selected_type == 'patchcord':
            items = items.filter(
                Q(spec_details__icontains=search_query) |
                Q(vendor__icontains=search_query) |
                Q(location__icontains=search_query)
            )
        elif selected_type == 'sfp':
            items = items.filter(
                Q(device_type__icontains=search_query) |
                Q(vendor__icontains=search_query) |
                Q(location__icontains=search_query)
            )
        elif selected_type == 'laptop':
            items = items.filter(
                Q(device_model__icontains=search_query) |
                Q(vendor__icontains=search_query) |
                Q(serial_no__icontains=search_query) |
                Q(location__icontains=search_query)
            )
        elif selected_type == 'mobile':
            items = items.filter(
                Q(device_model__icontains=search_query) |
                Q(vendor__icontains=search_query) |
                Q(imei__icontains=search_query) |
                Q(location__icontains=search_query)
            )

    # Get selected item if id present
    selected_item = None
    if selected_item_id:
        try:
            selected_item = items.get(id=selected_item_id)
        except:
            selected_item = None

    context = {
        'selected_type': selected_type,
        'search_query': search_query,
        'items': items,
        'selected_item': selected_item,
        'inventory_types': list(queryset_map.keys()),
    }
    return render(request, 'inventory.html', context)

@login_required
def add_inventory(request):
    # Get the inventory type from GET or POST
    inventory_type = request.GET.get('type') or request.POST.get('type')
    form = None

    # Map type string to form class
    form_classes = {
        'switch': SwitchForm,
        'olt': OLTForm,
        'patchcord': PatchCordForm,
        # add other types here
    }

    if inventory_type not in form_classes:
        # No or invalid type: show type selection page or error
        return render(request, 'select_inventory_type.html', {
            'types': form_classes.keys()
        })

    FormClass = form_classes[inventory_type]

    if request.method == 'POST':
        form = FormClass(request.POST)
        if form.is_valid():
            form.save()
            # redirect to inventory list or detail page after adding
            return redirect('inventory')  
    else:
        form = FormClass()

    return render(request, 'add_inventory.html', {
        'form': form,
        'inventory_type': inventory_type,
    })
def export_inventory_excel(request):
    query = request.GET.get('q', '')
    inv_type = request.GET.get('inventory_type', 'all')  # e.g., switch, olt, patchcord
    download_choice = request.GET.get('download_choice', 'all')  # 'all' or 'specific'
    # For 'specific' mode, export all items of the selected inventory_type (ignoring item_id)

    wb = openpyxl.Workbook()

    # Helper to add data to a sheet
    def add_sheet(wb, title, headers, queryset, fields):
        ws = wb.create_sheet(title=title)
        ws.append(headers)
        for item in queryset:
            row = [getattr(item, f) for f in fields]
            ws.append(row)

    if download_choice == 'all':
        # Remove default sheet created by openpyxl
        default_sheet = wb.active
        wb.remove(default_sheet)

        # Export all inventory types, each in its own sheet
        # Switches
        switches = Switch.objects.all()
        if query:
            switches = switches.filter(
                Q(device_model__icontains=query) |
                Q(vendor__icontains=query) |
                Q(serial_no__icontains=query) |
                Q(location__icontains=query)
            )
        add_sheet(
            wb,
            "Switches",
            ['Device Model', 'Vendor', 'Serial No', 'Location', 'Status'],
            switches,
            ['device_model', 'vendor', 'serial_no', 'location', 'status']
        )

        # OLTs
        olts = OLT.objects.all()
        if query:
            olts = olts.filter(
                Q(device_model__icontains=query) |
                Q(vendor__icontains=query) |
                Q(serial_no__icontains=query) |
                Q(location__icontains=query)
            )
        add_sheet(
            wb,
            "OLTs",
            ['Device Model', 'Vendor', 'Serial No', 'Location', 'Status'],
            olts,
            ['device_model', 'vendor', 'serial_no', 'location', 'status']
        )

        # Patchcords
        patchcords = PatchCord.objects.all()
        if query:
            patchcords = patchcords.filter(
                Q(spec_details__icontains=query) |
                Q(vendor__icontains=query) |
                Q(location__icontains=query)
            )
        add_sheet(
            wb,
            "PatchCords",
            ['Spec Details', 'Vendor', 'Location', 'Status'],
            patchcords,
            ['spec_details', 'vendor', 'location', 'status']
        )

    else:
        # download_choice == 'specific'
        # Export only the selected inventory type (all items)
        if inv_type == 'switch':
            queryset = Switch.objects.all()
            if query:
                queryset = queryset.filter(
                    Q(device_model__icontains=query) |
                    Q(vendor__icontains=query) |
                    Q(serial_no__icontains=query) |
                    Q(location__icontains=query)
                )
            ws = wb.active
            ws.title = "Switches"
            headers = ['Device Model', 'Vendor', 'Serial No', 'Location', 'Status']
            ws.append(headers)
            for item in queryset:
                ws.append([
                    item.device_model,
                    item.vendor,
                    item.serial_no,
                    item.location,
                    item.status,
                ])

        elif inv_type == 'olt':
            queryset = OLT.objects.all()
            if query:
                queryset = queryset.filter(
                    Q(device_model__icontains=query) |
                    Q(vendor__icontains=query) |
                    Q(serial_no__icontains=query) |
                    Q(location__icontains=query)
                )
            ws = wb.active
            ws.title = "OLTs"
            headers = ['Device Model', 'Vendor', 'Serial No', 'Location', 'Status']
            ws.append(headers)
            for item in queryset:
                ws.append([
                    item.device_model,
                    item.vendor,
                    item.serial_no,
                    item.location,
                    item.status,
                ])

        elif inv_type == 'patchcord':
            queryset = PatchCord.objects.all()
            if query:
                queryset = queryset.filter(
                    Q(spec_details__icontains=query) |
                    Q(vendor__icontains=query) |
                    Q(location__icontains=query)
                )
            ws = wb.active
            ws.title = "PatchCords"
            headers = ['Spec Details', 'Vendor', 'Location', 'Status']
            ws.append(headers)
            for item in queryset:
                ws.append([
                    item.spec_details,
                    item.vendor,
                    item.location,
                    item.status,
                ])
        else:
            # Default/fallback - empty sheet
            ws = wb.active
            ws.title = "Inventory"
            ws.append(['No data available'])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    filename = f"inventory_{inv_type if download_choice == 'specific' else 'all'}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'

    wb.save(response)
    return response


@login_required
@never_cache
def show_logs(request):
    log_file_path = os.path.join(settings.BASE_DIR, 'inventory_actions.log')
    logs = []
    if os.path.exists(log_file_path):
        with open(log_file_path, 'r') as f:
            logs = f.readlines()[-100:]
    return render(request, 'dashboard/logs.html', {'logs': logs})
