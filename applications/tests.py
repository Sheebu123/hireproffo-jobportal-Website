from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from applications.models import Application, Job
from users.models import UserProfile


class ApplicationFlowTests(TestCase):
    def setUp(self):
        self.candidate = User.objects.create_user(username="cand@example.com", email="cand@example.com", password="pass12345")
        self.recruiter = User.objects.create_user(username="rec@example.com", email="rec@example.com", password="pass12345")
        self.recruiter.profile.role = UserProfile.ROLE_RECRUITER
        self.recruiter.profile.save()
        self.job = Job.objects.create(
            recruiter=self.recruiter,
            title="Backend Engineer",
            location="Remote",
            experience="2+ years",
            description="Django APIs",
            is_active=True,
        )

    def test_candidate_can_apply_once(self):
        self.client.login(username="cand@example.com", password="pass12345")
        pdf = SimpleUploadedFile("resume.pdf", b"%PDF-1.4 test", content_type="application/pdf")
        response = self.client.post(
            f"/application/apply/{self.job.id}",
            {
                "full_name": "Candidate One",
                "phone": "+911234567890",
                "portfolio": "https://example.com",
                "cover_letter": "hello",
                "resume": pdf,
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Application.objects.filter(user=self.candidate, job=self.job).count(), 1)

    def test_duplicate_application_blocked(self):
        self.client.login(username="cand@example.com", password="pass12345")
        pdf1 = SimpleUploadedFile("resume.pdf", b"%PDF-1.4 test", content_type="application/pdf")
        self.client.post(
            f"/application/apply/{self.job.id}",
            {
                "full_name": "Candidate One",
                "phone": "+911234567890",
                "portfolio": "",
                "cover_letter": "",
                "resume": pdf1,
            },
            follow=True,
        )
        pdf2 = SimpleUploadedFile("resume2.pdf", b"%PDF-1.4 test2", content_type="application/pdf")
        self.client.post(
            f"/application/apply/{self.job.id}",
            {
                "full_name": "Candidate One",
                "phone": "+911234567890",
                "portfolio": "",
                "cover_letter": "",
                "resume": pdf2,
            },
            follow=True,
        )
        self.assertEqual(Application.objects.filter(user=self.candidate, job=self.job).count(), 1)

    def test_recruiter_cannot_apply(self):
        self.client.login(username="rec@example.com", password="pass12345")
        response = self.client.get(f"/application/apply/{self.job.id}")
        self.assertEqual(response.status_code, 403)

    def test_recruiter_can_update_status_and_remark(self):
        application = Application.objects.create(
            user=self.candidate,
            job=self.job,
            full_name="Candidate One",
            phone="+911234567890",
        )
        self.client.login(username="rec@example.com", password="pass12345")
        self.client.post(
            f"/application/recruiter/application/{application.id}/status/",
            {"status": Application.STATUS_SHORTLISTED, "remark": "Good profile"},
            follow=True,
        )
        application.refresh_from_db()
        self.assertEqual(application.status, Application.STATUS_SHORTLISTED)
        self.assertEqual(application.remark, "Good profile")
