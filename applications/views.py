from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ApplicationForm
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
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            if Application.objects.filter(user=request.user, job=job).exists():
                messages.error(request, "You have already applied for this job.")
            else:
                Application.objects.create(
                    user=request.user,
                    job=job,
                    full_name=form.cleaned_data["full_name"],
                    phone=form.cleaned_data["phone"],
                    portfolio=form.cleaned_data.get("portfolio", ""),
                    cover_letter=form.cleaned_data.get("cover_letter", ""),
                    resume=form.cleaned_data["resume"],
                )
                messages.success(request, "Application submitted successfully.")
                return redirect("applications:my_applications")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ApplicationForm()

    return render(request, "applications/apply.html", {"job": job, "form": form})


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
    status = request.GET.get("status", "").strip()
    job_id = request.GET.get("job", "").strip()
    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()

    if status:
        applications = applications.filter(status=status)
    if job_id.isdigit():
        applications = applications.filter(job_id=int(job_id))
    if date_from:
        applications = applications.filter(created_at__date__gte=date_from)
    if date_to:
        applications = applications.filter(created_at__date__lte=date_to)

    recruiter_jobs = Job.objects.filter(recruiter=request.user).order_by("title")
    return render(
        request,
        "applications/recruiter_applications.html",
        {
            "applications": applications,
            "status_choices": Application.STATUS_CHOICES,
            "jobs": recruiter_jobs,
            "selected_status": status,
            "selected_job": job_id,
            "selected_date_from": date_from,
            "selected_date_to": date_to,
        },
    )


@login_required(login_url="/users/login/")
def recruiter_job_edit(request, job_id):
    if not is_recruiter(request.user):
        return render(request, "applications/access_denied.html", status=403)

    job = get_object_or_404(Job, id=job_id, recruiter=request.user)
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        location = request.POST.get("location", "").strip()
        experience = request.POST.get("experience", "").strip()
        description = request.POST.get("description", "").strip()

        if not title or not location or not experience:
            messages.error(request, "Title, location, and experience are required.")
        else:
            job.title = title
            job.location = location
            job.experience = experience
            job.description = description
            job.save()
            messages.success(request, "Job updated successfully.")
            return redirect("applications:recruiter_dashboard")

    return render(request, "applications/recruiter_job_edit.html", {"job": job})


@login_required(login_url="/users/login/")
def recruiter_job_toggle(request, job_id):
    if not is_recruiter(request.user):
        return render(request, "applications/access_denied.html", status=403)

    job = get_object_or_404(Job, id=job_id, recruiter=request.user)
    if request.method == "POST":
        job.is_active = not job.is_active
        job.save(update_fields=["is_active"])
        messages.success(request, "Job status updated.")
    return redirect("applications:recruiter_dashboard")

