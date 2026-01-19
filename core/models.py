from django.db import models


class ItemCategories(models.Model):
    cat_id = models.AutoField(primary_key=True)
    cat_name = models.CharField(unique=True, max_length=100)
    description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "item_categories"

    def __str__(self):
        return self.cat_name


class Locations(models.Model):
    location_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200)
    area = models.CharField(max_length=200, blank=True, null=True)
    building = models.CharField(max_length=200, blank=True, null=True)
    floor = models.CharField(max_length=50, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    pincode = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    class Meta:
        db_table = "locations"

    def __str__(self):
        return self.name


class Users(models.Model):
    user_id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=200)
    email = models.CharField(unique=True, max_length=150, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    role = models.CharField(max_length=30, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.full_name


class LostReports(models.Model):
    LOST_STATUS = [
        ("open", "Open"),
        ("matched", "Matched"),
        ("claimed", "Claimed"),
        ("closed", "Closed"),
    ]
    lost_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        Users, on_delete=models.SET_NULL, blank=True, null=True, related_name="lost_reports"
    )
    cat = models.ForeignKey(
        ItemCategories, on_delete=models.PROTECT, related_name="lost_reports"
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    unique_markings = models.CharField(max_length=255, blank=True, null=True)
    lost_date = models.DateField(blank=True, null=True)
    lost_location = models.ForeignKey(
        Locations, on_delete=models.SET_NULL, blank=True, null=True, related_name="lost_here"
    )
    status = models.CharField(max_length=30, blank=True,choices=LOST_STATUS, null=True, default="open")
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, blank=True, null=True)

    class Meta:
        db_table = "lost_reports"

    def __str__(self):
        return f"[Lost] {self.title}"


class FoundReports(models.Model):
    FOUND_STATUS = [
        ("in_inventory", "In Inventory"),
        ("matched", "Matched"),
        ("claimed", "Claimed"),
        ("returned", "Returned"),
    ]
    found_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        Users, on_delete=models.SET_NULL, blank=True, null=True, related_name="found_reports"
    )
    cat = models.ForeignKey(
        ItemCategories, on_delete=models.PROTECT, related_name="found_reports"
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    unique_markings = models.CharField(max_length=255, blank=True, null=True)
    found_date = models.DateField(blank=True, null=True)
    found_location = models.ForeignKey(
        Locations, on_delete=models.SET_NULL, blank=True, null=True, related_name="found_here"
    )
    storage_location = models.CharField(max_length=200, blank=True, null=True)
    tag_code = models.CharField(unique=True, max_length=50, blank=True, null=True)
    status = models.CharField(max_length=30, blank=True, choices=FOUND_STATUS, null=True, default="in_inventory")
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, blank=True, null=True)

    class Meta:
        db_table = "found_reports"

    def __str__(self):
        return f"[Found] {self.title}"


class Matches(models.Model):
    match_id = models.AutoField(primary_key=True)
    lost = models.ForeignKey(LostReports, on_delete=models.CASCADE, related_name="matches")
    found = models.ForeignKey(FoundReports, on_delete=models.CASCADE, related_name="matches")
    score = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=30, blank=True, null=True, default="pending")
    created_by = models.ForeignKey(
        Users, on_delete=models.SET_NULL, db_column="created_by", blank=True, null=True
    )
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    class Meta:
        db_table = "matches"
        unique_together = (("lost", "found"),)

    def __str__(self):
        return f"Match L{self.lost_id}-F{self.found_id} ({self.score})"


class Claims(models.Model):
    CLAIM_STATUS = [
        ("under_review", "Under review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]
    claim_id = models.AutoField(primary_key=True)
    found = models.ForeignKey(FoundReports, on_delete=models.CASCADE, related_name="claims")
    lost = models.ForeignKey(LostReports, on_delete=models.SET_NULL, blank=True, null=True, related_name="claims")
    claimant_user = models.ForeignKey(Users, on_delete=models.SET_NULL, blank=True, null=True)
    claim_date = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    status = models.CharField(max_length=30, blank=True,choices=CLAIM_STATUS, null=True, default="under_review")
    notes = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "claims"

    def __str__(self):
        return f"Claim #{self.claim_id}"


class Handovers(models.Model):
    handover_id = models.AutoField(primary_key=True)
    claim = models.ForeignKey(Claims, on_delete=models.CASCADE, related_name="handovers")
    staff_user = models.ForeignKey(Users, on_delete=models.SET_NULL, blank=True, null=True)
    handover_date = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    recipient_name = models.CharField(max_length=200, blank=True, null=True)
    recipient_id_proof = models.CharField(max_length=200, blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "handovers"

    def __str__(self):
        return f"Handover #{self.handover_id}"


class InventoryTransactions(models.Model):
    tx_id = models.AutoField(primary_key=True)
    found = models.ForeignKey(FoundReports, on_delete=models.CASCADE, related_name="transactions")
    tx_type = models.CharField(max_length=20)  # IN / OUT / MOVE
    from_location = models.CharField(max_length=200, blank=True, null=True)
    to_location = models.CharField(max_length=200, blank=True, null=True)
    reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    reference_id = models.IntegerField(blank=True, null=True)

    class Meta:
        db_table = "inventory_transactions"


class LostPhotos(models.Model):
    photo_id = models.AutoField(primary_key=True)
    lost = models.ForeignKey(LostReports, on_delete=models.CASCADE, related_name="photos")
    url = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    class Meta:
        db_table = "lost_photos"


class FoundPhotos(models.Model):
    photo_id = models.AutoField(primary_key=True)
    found = models.ForeignKey(FoundReports, on_delete=models.CASCADE, related_name="photos")
    url = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    class Meta:
        db_table = "found_photos"
