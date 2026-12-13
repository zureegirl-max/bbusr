from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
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

    try:
        per_page = int(request.GET.get("per_page", 25))
    except ValueError:
        per_page = 25
    if per_page not in (25, 50, 100, 200):
        per_page = 25

    paginator = Paginator(qs, per_page)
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


@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == "POST":
        student.student_id = request.POST.get("student_id", student.student_id).strip()
        student.name_kh = request.POST.get("name_kh", student.name_kh).strip()
        student.name_en = request.POST.get("name_en", student.name_en).strip()
        student.gender = request.POST.get("gender", student.gender).strip()
        student.date_of_birth = request.POST.get("date_of_birth", student.date_of_birth).strip()
        student.major = request.POST.get("major", student.major).strip()
        student.province = request.POST.get("province", student.province).strip()
        gpa_raw = request.POST.get("gpa", "").strip()
        if gpa_raw != "":
            student.gpa = gpa_raw
        student.phone = request.POST.get("phone", student.phone).strip()
        student.save()
        messages.success(request, f"បានកែប្រែព័ត៌មាននិស្សិត {student.student_id} រួចរាល់។")
        return redirect("student_list")

    return render(request, "student/update.html", {
        "student": student,
    })


@login_required
@require_POST
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student_code = student.student_id
    student.delete()
    messages.success(request, f"បានលុបនិស្សិត {student_code} ចេញពីប្រព័ន្ធរួចរាល់។")
    return redirect("student_list")


def user_login(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"ស្វាគមន៍ {user.username}! បានចូលប្រើប្រព័ន្ធជោគជ័យ។")
            next_url = request.GET.get("next") or "home"
            return redirect(next_url)
        messages.error(request, "ឈ្មោះអ្នកប្រើប្រាស់ ឬពាក្យសម្ងាត់មិនត្រឹមត្រូវទេ។")
    else:
        form = AuthenticationForm(request)

    return render(request, "registration/login.html", {"form": form})


def user_signup(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"បង្កើតគណនី {user.username} រួចរាល់!")
            return redirect("home")
        messages.error(request, "សូមពិនិត្យព័ត៌មានដែលបានបញ្ចូលម្តងទៀត។")
    else:
        form = UserCreationForm()

    return render(request, "registration/signup.html", {"form": form})


@require_POST
def user_logout(request):
    logout(request)
    messages.info(request, "អ្នកបានចាកចេញពីប្រព័ន្ធ (Signed out)។")
    return redirect("login")