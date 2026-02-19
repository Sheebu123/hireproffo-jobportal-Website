from django.shortcuts import render
from applications.models import Job
from applications.views import ensure_default_jobs

def home(request):
    return render(request, "core/home.html")


def jobs(request):
    ensure_default_jobs()
    jobs_qs = Job.objects.filter(is_active=True).order_by("-created_at")
    return render(request, "core/job.html", {"jobs": jobs_qs})
