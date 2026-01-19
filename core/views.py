from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.generic import ListView, DetailView

from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login as auth_login

from .models import LostReports, FoundReports, Matches, Claims, Users  
from .forms import LostReportForm, FoundReportForm, MatchForm, ClaimForm, SignUpForm


# ---------------------------
# Helpers
# ---------------------------
def _is_staff(user):
    return user.is_staff

def _users_row_for(auth_user):
    """
    Map django.contrib.auth.models.User -> core.Users row.
    Tries email first; falls back to full_name/username. Creates one if missing.
    """
    if not auth_user:
        return None

    
    if auth_user.email:
        u = Users.objects.filter(email=auth_user.email).first()
        if u:
            return u

    
    full_name = (auth_user.get_full_name() or auth_user.username).strip()
    u = Users.objects.filter(full_name=full_name).first()
    if u:
        return u

    
    return Users.objects.create(full_name=full_name, email=auth_user.email or None)


# ---------------------------
# Home
# ---------------------------
def home(request):
    return render(request, "core/home.html")


# ---------------------------
# Signup
# ---------------------------
def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)   
            return redirect("home")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})


# ---------------------------
# Lost items
# ---------------------------
class LostList(ListView):
    model = LostReports
    template_name = "core/lost_list.html"
    context_object_name = "items"
    paginate_by = 10

    def get_queryset(self):
        q = self.request.GET.get("q", "")
        qs = LostReports.objects.select_related("cat", "lost_location").order_by("-created_at")
        if q:
            qs = qs.filter(
                Q(title__icontains=q) |
                Q(description__icontains=q) |
                Q(brand__icontains=q) |
                Q(color__icontains=q) |
                Q(unique_markings__icontains=q)
            )
        return qs


class LostDetail(DetailView):
    model = LostReports
    pk_url_kwarg = "lost_id"
    template_name = "core/lost_detail.html"
    context_object_name = "obj"


@login_required
def lost_create(request):
    if request.method == "POST":
        form = LostReportForm(request.POST)
        if form.is_valid():
            obj = form.save()
            return redirect("lost_detail", lost_id=obj.pk)
    else:
        form = LostReportForm()
    return render(request, "core/lost_form.html", {"form": form})


# ---------------------------
# Found items
# ---------------------------
class FoundList(ListView):
    model = FoundReports
    template_name = "core/found_list.html"
    context_object_name = "items"
    paginate_by = 10

    def get_queryset(self):
        q = self.request.GET.get("q", "")
        qs = FoundReports.objects.select_related("cat", "found_location").order_by("-created_at")
        if q:
            qs = qs.filter(
                Q(title__icontains=q) |
                Q(description__icontains=q) |
                Q(brand__icontains=q) |
                Q(color__icontains=q) |
                Q(tag_code__icontains=q)
            )
        return qs


class FoundDetail(DetailView):
    model = FoundReports
    pk_url_kwarg = "found_id"
    template_name = "core/found_detail.html"
    context_object_name = "obj"


@login_required  
def found_create(request):
    if request.method == "POST":
        form = FoundReportForm(request.POST)
        if form.is_valid():
            obj = form.save()
            return redirect("found_detail", found_id=obj.pk)
    else:
        form = FoundReportForm()
    return render(request, "core/found_form.html", {"form": form})


# ---------------------------
# Matches (STAFF-ONLY)
# ---------------------------
@user_passes_test(_is_staff)
def match_create(request):
    if request.method == "POST":
        form = MatchForm(request.POST)
        if form.is_valid():
            m = form.save(commit=False)
            m.created_by = _users_row_for(request.user)
            m.save()

            
            if m.lost.status == "open":
                m.lost.status = "matched"
                m.lost.save(update_fields=["status"])
            if m.found.status in ("in_inventory", "unclaimed"):
                m.found.status = "matched"
                m.found.save(update_fields=["status"])

            return redirect("found_detail", found_id=m.found_id)
    else:
        form = MatchForm()
    return render(request, "core/match_form.html", {"form": form})



# ---------------------------
# Claims
# ---------------------------
@login_required
def claim_create(request, found_id=None):
    initial = {}
    if found_id:
        initial["found"] = found_id
    if request.method == "POST":
        form = ClaimForm(request.POST, initial=initial)
        if form.is_valid():
            c = form.save()
            return redirect("found_detail", found_id=c.found_id)
    else:
        form = ClaimForm(initial=initial)
    return render(request, "core/claim_form.html", {"form": form})


# =========================================================================
# Staff Dashboard + Approvals (staff-only)
# =========================================================================
@user_passes_test(_is_staff)
def staff_dashboard(request):
    kpi = {
        "lost_open": LostReports.objects.filter(status="open").count(),
        "found_inventory": FoundReports.objects.filter(status="in_inventory").count(),
        "claims_pending": Claims.objects.filter(status="under_review").count(),

        "matches_pending": (
            Matches.objects
            .filter(status="pending")
            .exclude(lost__status="closed")
            .exclude(found__status="returned")
            .count()
        ),
    }

    pending_claims = (
        Claims.objects.select_related("found", "lost", "claimant_user")
        .filter(status="under_review")
        .order_by("-claim_date")
    )

    pending_matches = (
        Matches.objects.select_related("lost", "found")
        .filter(status="pending")
        .exclude(lost__status="closed")
        .exclude(found__status="returned")
        .order_by("-created_at")
    )

    recent_found = FoundReports.objects.order_by("-created_at")[:10]
    recent_lost  = LostReports.objects.order_by("-created_at")[:10]

    ctx = {
        "kpi": kpi,
        "pending_claims": pending_claims,
        "pending_matches": pending_matches,
        "recent_found": recent_found,
        "recent_lost": recent_lost,
    }
    return render(request, "core/staff_dashboard.html", ctx)



from django.db import connection
from django.contrib.auth.decorators import user_passes_test

@user_passes_test(_is_staff)
def approve_claim(request, claim_id):
    if request.method == "POST":
        with connection.cursor() as cur:
            cur.execute("CALL approve_claim_sp(%s)", [claim_id])
    return redirect("staff_dashboard")

@user_passes_test(_is_staff)
def reject_claim(request, claim_id):
    """Reject claim (no status changes to lost/found)."""
    if request.method == "POST":
        c = get_object_or_404(Claims, pk=claim_id)
        c.status = "rejected"
        c.save(update_fields=["status"])
    return redirect("staff_dashboard")
