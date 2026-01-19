from django.contrib import admin
from . import models

@admin.register(models.ItemCategories)
class ItemCategoriesAdmin(admin.ModelAdmin):
    list_display = ("cat_id", "cat_name")

@admin.register(models.Locations)
class LocationsAdmin(admin.ModelAdmin):
    list_display = ("location_id", "name", "city", "state", "pincode", "created_at")
    search_fields = ("name", "city", "state", "pincode")

@admin.register(models.Users)
class UsersAdmin(admin.ModelAdmin):
    list_display = ("user_id", "full_name", "email", "phone", "role", "department")
    search_fields = ("full_name", "email", "phone")

@admin.register(models.LostReports)
class LostReportsAdmin(admin.ModelAdmin):
    list_display = ("lost_id", "title", "cat", "lost_date", "status")
    search_fields = ("title", "brand", "color", "unique_markings")
    list_filter = ("status", "cat")

@admin.register(models.FoundReports)
class FoundReportsAdmin(admin.ModelAdmin):
    list_display = ("found_id", "title", "cat", "found_date", "status", "tag_code")
    search_fields = ("title", "brand", "color", "tag_code")
    list_filter = ("status", "cat")

@admin.register(models.Matches)
class MatchesAdmin(admin.ModelAdmin):
    list_display = ("match_id", "lost", "found", "score", "status", "created_at")

@admin.register(models.Claims)
class ClaimsAdmin(admin.ModelAdmin):
    list_display = ("claim_id", "found", "lost", "claimant_user", "status", "claim_date")

@admin.register(models.Handovers)
class HandoversAdmin(admin.ModelAdmin):
    list_display = ("handover_id", "claim", "staff_user", "handover_date")

@admin.register(models.InventoryTransactions)
class InventoryTransactionsAdmin(admin.ModelAdmin):
    list_display = ("tx_id", "found", "tx_type", "created_at")

@admin.register(models.LostPhotos)
class LostPhotosAdmin(admin.ModelAdmin):
    list_display = ("photo_id", "lost", "url", "created_at")

@admin.register(models.FoundPhotos)
class FoundPhotosAdmin(admin.ModelAdmin):
    list_display = ("photo_id", "found", "url", "created_at")
