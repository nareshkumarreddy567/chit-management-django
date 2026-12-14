from django.urls import path
from . import views
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("scheme/<int:scheme_id>/", views.scheme_detail, name="scheme_detail"),
    path("month/<int:month_id>/", views.month_detail, name="month_detail"),
    path("month/<int:month_id>/payment/<int:payment_id>/toggle/", views.toggle_payment, name="toggle_payment"),
    path("month/<int:month_id>/export/", views.export_month_csv, name="export_month_csv"),
]
