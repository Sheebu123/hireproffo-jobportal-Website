from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from users.models import UserProfile


def register(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        role = request.POST.get("role", UserProfile.ROLE_CANDIDATE)

        if not first_name or not email or not password:
            messages.error(request, "First name, email, and password are required.")
            return render(request, "users/register.html")

        if User.objects.filter(username=email).exists():
            messages.error(request, "An account with this email already exists.")
            return render(request, "users/register.html")

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
        user.profile.role = role if role in {UserProfile.ROLE_CANDIDATE, UserProfile.ROLE_RECRUITER} else UserProfile.ROLE_CANDIDATE
        user.profile.save()
        auth_login(request, user)
        messages.success(request, "Account created. You are now logged in.")
        return redirect("core:home")

    return render(request, 'users/register.html')


def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        user = authenticate(request, username=email, password=password)

        if user is None:
            messages.error(request, "Invalid email or password.")
            return render(request, "users/login.html")

        auth_login(request, user)
        messages.success(request, "Welcome back.")
        return redirect("core:home")

    return render(request, 'users/login.html')


def logout_view(request):
    if request.method == "POST":
        auth_logout(request)
        messages.success(request, "You have been logged out.")
        return redirect("core:home")
    return render(request, "users/logout.html")


@login_required(login_url="/users/login/")
def profile_view(request):
    profile = request.user.profile

    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        bio = request.POST.get("bio", "").strip()
        resume = request.FILES.get("resume")

        if not first_name:
            messages.error(request, "First name is required.")
            return render(request, "users/profile.html")

        request.user.first_name = first_name
        request.user.last_name = last_name
        request.user.save(update_fields=["first_name", "last_name"])

        profile.phone = phone
        profile.bio = bio
        if resume:
            if not resume.name.lower().endswith(".pdf"):
                messages.error(request, "Profile resume must be a PDF.")
                return render(request, "users/profile.html")
            profile.resume = resume
        profile.save()
        messages.success(request, "Profile updated successfully.")
        return redirect("users:profile")

    return render(request, "users/profile.html")

