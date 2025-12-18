from django.urls import path
from . import views

urlpatterns = [
    path("", views.sales_list, name="sales_list"),
    path("new/", views.sale_create, name="sale_create"),
    path("report/", views.report_view, name="profit_report"),
]