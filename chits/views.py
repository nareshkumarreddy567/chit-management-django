import csv
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Sum
from .models import ChitScheme, ChitMonth, Payment

def dashboard(request):
    schemes = ChitScheme.objects.filter(active=True).prefetch_related("members", "months")
    cards = []
    for scheme in schemes:
        months = scheme.months.all()
        collected = Payment.objects.filter(chit_month__scheme=scheme).aggregate(v=Sum("amount_paid"))["v"] or 0
        due = Payment.objects.filter(chit_month__scheme=scheme).aggregate(v=Sum("amount_due"))["v"] or 0
        pending = max(0, due - collected)
        cards.append({"scheme": scheme, "collected": collected, "pending": pending,
                      "profit": scheme.total_profit_recorded, "profit_remaining": scheme.profit_remaining})
    return render(request, "chits/dashboard.html", {"cards": cards})

def scheme_detail(request, scheme_id):
    scheme = get_object_or_404(ChitScheme, pk=scheme_id)
    months = scheme.months.all()
    return render(request, "chits/scheme_detail.html", {"scheme": scheme, "months": months})

def month_detail(request, month_id):
    month = get_object_or_404(ChitMonth, pk=month_id)
    payments = month.payments.select_related("member")
    return render(request, "chits/month_detail.html", {"month": month, "payments": payments})

@staff_member_required
def toggle_payment(request, month_id, payment_id):
    if request.method != "POST":
        return redirect("month_detail", month_id=month_id)
    payment = get_object_or_404(Payment, pk=payment_id, chit_month_id=month_id)
    if payment.status == "PAID":
        payment.amount_paid = 0
        payment.paid_on = None
    else:
        payment.amount_paid = payment.amount_due
        from django.utils import timezone
        payment.paid_on = timezone.localdate()
    payment.status = "PAID" if payment.amount_paid >= payment.amount_due else "PENDING"
    payment.save()
    messages.success(request, f"{payment.member.full_name}: {payment.get_status_display()}.")
    return redirect("month_detail", month_id=month_id)

@staff_member_required
def export_month_csv(request, month_id):
    month = get_object_or_404(ChitMonth, pk=month_id)
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="month-{month.month_number}-payments.csv"'
    writer = csv.writer(response)
    writer.writerow(["Member No", "Member", "Phone", "Amount Due", "Amount Paid", "Status", "Paid On"])
    for p in month.payments.select_related("member"):
        writer.writerow([p.member.member_number, p.member.full_name, p.member.phone, p.amount_due, p.amount_paid, p.status, p.paid_on or ""])
    return response
