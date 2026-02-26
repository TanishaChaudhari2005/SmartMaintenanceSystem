from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Machine, Maintenance, Profile,Issue

# ======================
# BASIC PAGES
# ======================

def menu(request):
    return render(request, "menu.html")
def predictive(request):
    return render(request, "predictive.html")
from django.db.models import Count

from datetime import date, timedelta
from .models import Machine, Maintenance

@login_required
def machinehealth(request):

    today = date.today()
    upcoming_limit = today + timedelta(days=3)

    machines = Machine.objects.all()

    # 🔄 Update Machine Status Automatically
    for machine in machines:
        maintenance = Maintenance.objects.filter(
            machine=machine
        ).order_by("-scheduled_date").first()

        if maintenance:
            if maintenance.scheduled_date == today:
                machine.status = "Critical"

            elif today < maintenance.scheduled_date <= upcoming_limit:
                machine.status = "Warning"

            elif maintenance.service_date:
                machine.status = "Healthy"

            else:
                machine.status = "Healthy"

            machine.save()

    # 🔢 Now Count Updated Status
    total = machines.count()
    healthy = machines.filter(status="Healthy").count()
    warning = machines.filter(status="Warning").count()
    critical = machines.filter(status="Critical").count()

    return render(request, "machinehealth.html", {
        "total": total,
        "healthy": healthy,
        "warning": warning,
        "critical": critical,
    })

def maintainancealert(request):
    return render(request, "maintainancealert.html")
def maintainance_predictor(request):
    return render(request, "maintainance_predictor.html")

@login_required
def reportissue(request):

    machines = Machine.objects.all()

    if request.method == "POST":

        machine_id = request.POST.get("machine")   # ✅ DEFINE FIRST
        description = request.POST.get("description")
        image = request.FILES.get("image")

        if not machine_id:
            messages.error(request, "Please select a machine.")
            return redirect("reportissue")

        machine = Machine.objects.filter(id=machine_id).first()

        if not machine:
            messages.error(request, "Invalid machine selected.")
            return redirect("reportissue")

        Issue.objects.create(
            machine=machine,
            user=request.user,
            description=description,
            image=image
        )

        messages.success(request, "Issue reported successfully!")
        return redirect("reportissue")

    return render(request, "reportissue.html", {"machines": machines})
    
# REGISTER
# ======================

def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        role = request.POST.get("role")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return redirect("register")

        user = User.objects.create_user(username=username, password=password)

        # Create profile with role
        Profile.objects.create(user=user, role=role)

        messages.success(request, "Registration successful! Please login.")
        return redirect("login")

    return render(request, "register.html")


# ======================
# LOGIN
# ======================

from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.shortcuts import render, redirect

def login_view(request):

    if request.method == "POST":

        # REGISTER
        if "register" in request.POST:
            username = request.POST.get("username")
            password = request.POST.get("password")

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists!")
                return redirect("login")

            user = User.objects.create_user(username=username, password=password)

            #  CREATE PROFILE HERE
            Profile.objects.create(user=user, role="owner")

            messages.success(request, "Registration successful! Please login.")
            return redirect("login")

        # LOGIN
        if "login" in request.POST:
            username = request.POST.get("username")
            password = request.POST.get("password")

            user = authenticate(request, username=username, password=password)

            if user:
                login(request, user)
                return redirect("menu")
            else:
                messages.error(request, "Invalid username or password")

    return render(request, "login.html")

# ======================
# DASHBOARD (ROLE BASED)
# ======================

from django.http import HttpResponse

def dashboard(request):
    return render(request, "login.html")

# ======================
# MACHINE
# ======================

@login_required
def machine_list(request):
    machines = Machine.objects.all()
    return render(request, "machine_list.html", {"machines": machines})


@login_required
def machine_detail(request, id):
    machine = get_object_or_404(Machine, id=id)

    usage_perc = (machine.usage_hours / machine.max_threshold) * 100

    return render(request, "machine_detail.html", {
        "machine": machine,
        "usage": usage_perc
    })


# @login_required
# def add_machine(request):
#     if request.method == "POST":
#         name = request.POST.get("name")
#         serial = request.POST.get("serial_number")
#         usage = request.POST.get("usage_hours")
#         threshold = request.POST.get("max_threshold")

#         if Machine.objects.filter(serial_number=serial).exists():
#             messages.error(request, "Serial Number already exists!")
#             return redirect("add_machine")

#         Machine.objects.create(
#             owner=request.user,
#             name=name,
#             serial_number=serial,
#             usage_hours=usage,
#             max_threshold=threshold
#         )

#         messages.success(request, "Machine Added Successfully!")
#         return redirect("machine_list")

#     return render(request, "add_machine.html")

from django.contrib import messages
from .models import Machine

def add_machine(request):
    if request.method == "POST":
        name = request.POST.get("name")
        serial_number = request.POST.get("serial_number")

        # Check if serial number already exists
        if Machine.objects.filter(serial_number=serial_number).exists():
            messages.error(request, "Serial number already exists!")
            return redirect("add_machine")

        Machine.objects.create(
            owner=request.user,
            name=name,
            serial_number=serial_number,
        )

        messages.success(request, "Machine added successfully!")
        return redirect("machine_list")

    return render(request, "core/register.html")
# ======================
# MAINTENANCE
# ======================

from django.shortcuts import render, redirect
from .models import Maintenance, Machine
from django.contrib.auth.models import User
from django.contrib import messages

def schedule(request):
    machines = Machine.objects.all()
    technicians = User.objects.all()

    if request.method == "POST":
        machine_id = request.POST.get("machine")
        scheduled_date = request.POST.get("scheduled_date")
        service_date = request.POST.get("service_date")
        description = request.POST.get("description")
        technician_id = request.POST.get("technician")
        cost = request.POST.get("cost")

        if machine_id and scheduled_date:
            machine = Machine.objects.get(id=machine_id)

            technician = None
            if technician_id:
                technician = User.objects.get(id=technician_id)

            Maintenance.objects.create(
                machine=machine,
                scheduled_date=scheduled_date,
                service_date=service_date if service_date else None,
                description=description,
                technician=technician,
                cost=cost if cost else 0
            )

            messages.success(request, "Maintenance scheduled successfully!")
            return redirect("schedule")

    return render(request, "schedule.html", {
        "machines": machines,
        "technicians": technicians
    })


@login_required
def maintainance_history(request, machine_id):
    machine = get_object_or_404(Machine, id=machine_id)
    history = machine.logs.all().order_by("-service_date")

    return render(request, "maintainance_history.html", {
        "machine": machine,
        "history": history
    })