from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path("lost/", views.LostList.as_view(), name="lost_list"),
    path("lost/new/", views.lost_create, name="lost_create"),
    path("lost/<int:lost_id>/", views.LostDetail.as_view(), name="lost_detail"),

    path("found/", views.FoundList.as_view(), name="found_list"),
    path("found/new/", views.found_create, name="found_create"),
    path("found/<int:found_id>/", views.FoundDetail.as_view(), name="found_detail"),

    path("match/new/", views.match_create, name="match_create"),
    path("claim/new/", views.claim_create, name="claim_create"),
    path("claim/new/<int:found_id>/", views.claim_create, name="claim_create_for_found"),
    
    path("staff/", views.staff_dashboard, name="staff_dashboard"),
    path("claim/<int:claim_id>/approve/", views.approve_claim, name="approve_claim"),
    path("claim/<int:claim_id>/reject/", views.reject_claim, name="reject_claim"),
]
