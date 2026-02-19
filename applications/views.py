from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .models import Application, Job


def ensure_default_jobs():
    if Job.objects.exists():
        return
    Job.objects.bulk_create(
        [
            Job(
                recruiter=None,
                title="Python Django Developer",
                location="Remote",
                experience="2-4 years",
                description="Build backend APIs and dashboard features.",
            ),
            Job(
                recruiter=None,
                title="Frontend Engineer",
                location="Hybrid",
                experience="1-3 years",
                description="Craft responsive UI and component systems.",
            ),
            Job(
                recruiter=None,
                title="Data Analyst",
                location="Onsite",
                experience="2+ years",
                description="Analyze user behavior and product metrics.",
            ),
        ]
    )


@login_required(login_url="/users/login/")
def apply(request, id):
    if is_recruiter(request.user):
        return render(request, "applications/access_denied.html", status=403)

    ensure_default_jobs()
    job = get_object_or_404(Job, id=id, is_active=True)

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        portfolio = request.POST.get("portfolio", "").strip()
        cover_letter = request.POST.get("cover_letter", "").strip()
        resume = request.FILES.get("resume")

        if not full_name or not phone:
            messages.error(request, "Full name and phone are required.")
            return render(request, "applications/apply.html", {"job": job})

        if not resume:
            messages.error(request, "Resume PDF is required.")
            return render(request, "applications/apply.html", {"job": job})

        if not resume.name.lower().endswith(".pdf"):
            messages.error(request, "Only PDF resume is allowed.")
            return render(request, "applications/apply.html", {"job": job})

        Application.objects.create(
            user=request.user,
            job=job,
            full_name=full_name,
            phone=phone,
            portfolio=portfolio,
            cover_letter=cover_letter,
            resume=resume,
        )
        messages.success(request, "Application submitted successfully.")
        return redirect("applications:my_applications")

    return render(request, "applications/apply.html", {"job": job})


@login_required(login_url="/users/login/")
def my_applications(request):
    if is_recruiter(request.user):
        return render(request, "applications/access_denied.html", status=403)

    applications = Application.objects.select_related("job").filter(user=request.user)
    return render(request, "applications/my_applications.html", {"applications": applications})


def is_recruiter(user):
    return user.is_superuser or (hasattr(user, "profile") and user.profile.role == "recruiter")


@login_required(login_url="/users/login/")
def recruiter_dashboard(request):
    if not is_recruiter(request.user):
        return render(request, "applications/access_denied.html", status=403)

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        location = request.POST.get("location", "").strip()
        experience = request.POST.get("experience", "").strip()
        description = request.POST.get("description", "").strip()

        if not title or not location or not experience:
            messages.error(request, "Title, location, and experience are required.")
        else:
            Job.objects.create(
                recruiter=request.user,
                title=title,
                location=location,
                experience=experience,
                description=description,
                is_active=True,
            )
            messages.success(request, "Job posted successfully.")
            return redirect("applications:recruiter_dashboard")

    jobs = Job.objects.filter(recruiter=request.user).order_by("-created_at")
    return render(
        request,
        "applications/recruiter_dashboard.html",
        {"jobs": jobs},
    )


@login_required(login_url="/users/login/")
def update_application_status(request, application_id):
    if not is_recruiter(request.user):
        return render(request, "applications/access_denied.html", status=403)

    application = get_object_or_404(
        Application.objects.select_related("job"),
        id=application_id,
        job__recruiter=request.user,
    )
    if request.method == "POST":
        new_status = request.POST.get("status", "")
        remark = request.POST.get("remark", "").strip()
        valid_statuses = {choice[0] for choice in Application.STATUS_CHOICES}
        if new_status not in valid_statuses:
            messages.error(request, "Invalid status selected.")
        else:
            application.status = new_status
            application.remark = remark
            application.save(update_fields=["status", "remark", "updated_at"])
            messages.success(request, "Application status updated.")
    return redirect("applications:recruiter_applications")


@login_required(login_url="/users/login/")
def recruiter_applications(request):
    if not is_recruiter(request.user):
        return render(request, "applications/access_denied.html", status=403)

    applications = Application.objects.select_related("user", "job").filter(job__recruiter=request.user)
    return render(
        request,
        "applications/recruiter_applications.html",
        {"applications": applications, "status_choices": Application.STATUS_CHOICES},
    )

