from django.urls import path
from . import views

app_name = "applications"

urlpatterns = [
    path("apply/<int:id>", views.apply, name="apply_job"),
    path("my-applications/", views.my_applications, name="my_applications"),
    path("recruiter/", views.recruiter_dashboard, name="recruiter_dashboard"),
    path("recruiter/applications/", views.recruiter_applications, name="recruiter_applications"),
    path("recruiter/application/<int:application_id>/status/", views.update_application_status, name="update_application_status"),
]
