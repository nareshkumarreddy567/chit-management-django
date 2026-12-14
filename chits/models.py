from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from decimal import Decimal

class ChitScheme(models.Model):
    name = models.CharField(max_length=80)
    face_value = models.PositiveIntegerField(choices=[(100000, "₹1,00,000"), (200000, "₹2,00,000")])
    member_limit = models.PositiveSmallIntegerField(default=16, validators=[MinValueValidator(1), MaxValueValidator(16)])
    duration_months = models.PositiveSmallIntegerField(default=16)
    monthly_contribution = models.PositiveIntegerField()
    profit_target = models.PositiveIntegerField()
    start_date = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def member_count(self):
        return self.members.count()

    @property
    def total_profit_recorded(self):
        return sum((m.organizer_profit for m in self.months.all()), Decimal("0"))

    @property
    def profit_remaining(self):
        return max(Decimal("0"), Decimal(self.profit_target) - self.total_profit_recorded)

class Member(models.Model):
    scheme = models.ForeignKey(ChitScheme, on_delete=models.CASCADE, related_name="members")
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20, blank=True)
    member_number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(16)])
    joined_on = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["member_number"]
        unique_together = [("scheme", "member_number")]

    def clean(self):
        if self.scheme_id and not self.pk and self.scheme.members.count() >= self.scheme.member_limit:
            raise ValidationError("This chit group already has 16 members.")

    def __str__(self):
        return f"{self.member_number:02d} - {self.full_name}"

class ChitMonth(models.Model):
    scheme = models.ForeignKey(ChitScheme, on_delete=models.CASCADE, related_name="months")
    month_number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(16)])
    due_date = models.DateField(null=True, blank=True)
    winner = models.ForeignKey(Member, null=True, blank=True, on_delete=models.SET_NULL, related_name="won_months")
    payout_amount = models.PositiveIntegerField(default=0)
    organizer_profit = models.PositiveIntegerField(default=0)
    payout_paid = models.BooleanField(default=False)
    notes = models.CharField(max_length=500, blank=True)

    class Meta:
        ordering = ["month_number"]
        unique_together = [("scheme", "month_number")]

    def clean(self):
        if self.winner_id and self.winner.scheme_id != self.scheme_id:
            raise ValidationError("Winner must belong to this chit group.")
        if self.payout_amount > self.scheme.face_value:
            raise ValidationError("Payout cannot exceed the chit face value.")
        if self.organizer_profit > max(0, self.scheme.face_value - self.payout_amount):
            raise ValidationError("Organizer profit cannot exceed the auction discount.")

    @property
    def gross_collection(self):
        return self.scheme.monthly_contribution * self.scheme.member_limit

    @property
    def auction_discount(self):
        return max(0, self.gross_collection - self.payout_amount)

    def __str__(self):
        return f"{self.scheme.name} - Month {self.month_number}"

class Payment(models.Model):
    STATUS = [("PENDING", "Pending"), ("PAID", "Paid")]
    chit_month = models.ForeignKey(ChitMonth, on_delete=models.CASCADE, related_name="payments")
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="payments")
    amount_due = models.PositiveIntegerField()
    amount_paid = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS, default="PENDING")
    paid_on = models.DateField(null=True, blank=True)
    reference = models.CharField(max_length=100, blank=True)

    class Meta:
        unique_together = [("chit_month", "member")]
        ordering = ["member__member_number"]

    def clean(self):
        if self.member.scheme_id != self.chit_month.scheme_id:
            raise ValidationError("Payment member and month must belong to the same scheme.")
        if self.amount_paid > self.amount_due:
            raise ValidationError("Amount paid cannot exceed amount due.")
        self.status = "PAID" if self.amount_paid >= self.amount_due else "PENDING"

    def __str__(self):
        return f"{self.member} / {self.chit_month} / {self.status}"
