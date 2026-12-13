from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .models import Student


def _build_page_range(paginator, current_page):
    num_pages = paginator.num_pages
    if num_pages <= 7:
        return list(range(1, num_pages + 1))

    pages = [1]
    start = max(2, current_page - 1)
    end = min(num_pages - 1, current_page + 1)

    if start > 2:
        pages.append("…")
    pages.extend(range(start, end + 1))
    if end < num_pages - 1:
        pages.append("…")
    pages.append(num_pages)
    return pages


@login_required
def home(request):
    total_students = Student.objects.count()
    return render(request, "home.html", {
        "total_students": total_students,
    })


@login_required
def student_list(request):
    q = (request.GET.get("q") or "").strip()
    qs = Student.objects.all().order_by("id")
    if q:
        qs = qs.filter(
            Q(student_id__icontains=q)
            | Q(name_kh__icontains=q)
            | Q(name_en__icontains=q)
            | Q(major__icontains=q)
            | Q(province__icontains=q)
        )

    students_data = [
        {
            "student_id": s.student_id,
            "khmer_name": s.name_kh,
            "english_name": s.name_en,
            "gender": s.gender,
            "date_of_birth": s.date_of_birth,
            "major": s.major,
            "city": s.province,
            "gpa": float(s.gpa) if s.gpa is not None else 0.0,
            "phone_number": s.phone,
        }
        for s in qs
    ]

    try:
        per_page = int(request.GET.get("per_page", 25))
    except ValueError:
        per_page = 25
    if per_page not in (25, 50, 100, 200):
        per_page = 25

    paginator = Paginator(students_data, per_page)
    page_number = request.GET.get("page", 1)
    students_page = paginator.get_page(page_number)

    return render(request, "student/student_list.html", {
        "students": students_page,
        "paginator": paginator,
        "page_range": _build_page_range(paginator, students_page.number),
        "per_page": per_page,
        "total_students": paginator.count,
        "q": q,
    })


@login_required
def student_register(request):
    submitted_student = None

    if request.method == "POST":
        student_data = {
            "student_id": request.POST.get("student_id", "").strip(),
            "name_kh": request.POST.get("name_kh", "").strip(),
            "name_en": request.POST.get("name_en", "").strip(),
            "gender": request.POST.get("gender", "").strip(),
            "date_of_birth": request.POST.get("date_of_birth", "").strip(),
            "major": request.POST.get("major", "").strip(),
            "province": request.POST.get("province", "").strip(),
            "gpa": request.POST.get("gpa", "").strip() or "0.00",
            "phone": request.POST.get("phone", "").strip(),
        }
        Student.objects.create(**student_data)
        submitted_student = student_data
        messages.success(request, f"បានរក្សាទុកនិស្សិត {student_data['student_id']} ចូលក្នុងប្រព័ន្ធរួចរាល់។")

    return render(request, "student/register.html", {
        "submitted_student": submitted_student,
    })