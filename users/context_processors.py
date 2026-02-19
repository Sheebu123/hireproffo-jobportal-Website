from users.models import UserProfile


def role_flags(request):
    is_recruiter = False
    user = request.user
    if user.is_authenticated:
        if user.is_superuser:
            is_recruiter = True
        else:
            profile, _ = UserProfile.objects.get_or_create(user=user)
            is_recruiter = profile.role == UserProfile.ROLE_RECRUITER
    return {"is_recruiter": is_recruiter}
