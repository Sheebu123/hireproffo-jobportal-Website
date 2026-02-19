import re
from django import forms
from .models import Application


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ["full_name", "phone", "portfolio", "resume", "cover_letter"]

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip()
        if not re.fullmatch(r"[0-9+\-\s]{10,20}", phone):
            raise forms.ValidationError("Enter a valid phone number.")
        return phone

    def clean_resume(self):
        resume = self.cleaned_data.get("resume")
        if not resume:
            raise forms.ValidationError("Resume PDF is required.")
        if not resume.name.lower().endswith(".pdf"):
            raise forms.ValidationError("Only PDF resume is allowed.")
        if resume.size > 2 * 1024 * 1024:
            raise forms.ValidationError("Resume size must be 2 MB or less.")
        return resume
