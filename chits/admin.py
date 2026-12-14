from django.contrib import admin
from .models import ChitScheme, Member, ChitMonth, Payment

class MemberInline(admin.TabularInline):
    model = Member
    extra = 0

class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0

@admin.register(ChitScheme)
class ChitSchemeAdmin(admin.ModelAdmin):
    list_display = ("name", "face_value", "monthly_contribution", "duration_months", "profit_target", "active")
    inlines = [MemberInline]

@admin.register(ChitMonth)
class ChitMonthAdmin(admin.ModelAdmin):
    list_display = ("scheme", "month_number", "winner", "payout_amount", "payout_paid", "organizer_profit")
    list_filter = ("scheme", "payout_paid")
    inlines = [PaymentInline]

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("member_number", "full_name", "scheme", "phone", "active")
    list_filter = ("scheme", "active")
    search_fields = ("full_name", "phone")

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("member", "chit_month", "amount_due", "amount_paid", "status", "paid_on")
    list_filter = ("status", "chit_month__scheme", "chit_month__month_number")
    search_fields = ("member__full_name", "reference")
