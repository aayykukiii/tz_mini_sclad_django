from django.shortcuts import render
from django.shortcuts import render, redirect
from django.core.paginator import Paginator
from django.core.exceptions import ValidationError
# from django.db.models import Q
from .services import create_sale, get_profit_report
from warehouse.models import Product
from .models import Sale


def sales_list(request):
    """Список продаж + фильтр по датам"""

    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    sales = Sale.objects.all()

    if date_from and date_to:
        sales = sales.filter(sold_at__date__gte=date_from,
                             sold_at__date__lte=date_to)

    # pagination
    paginator = Paginator(sales, 20)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, "sales/list.html", {
        "page_obj": page_obj
    })


def sale_create(request):
    """Создание продажи"""

    products = Product.objects.all()

    if request.method == "POST":
        product_id = request.POST.get("product")
        quantity = int(request.POST.get("quantity"))

        try:
            create_sale(product_id, quantity)
            return redirect("sales_list")

        except ValidationError as e:
            return render(request, "sales/form.html", {
                "products": products,
                "error": str(e)
            })

    return render(request, "sales/form.html", {
        "products": products
    })


def report_view(request):
    """Отчёт по прибыли"""

    date_from = request.GET.get("date_from")
    date_to = request.GET.get("date_to")

    report = None
    if date_from and date_to:
        report = get_profit_report(date_from, date_to)

    return render(request, "sales/report.html", {
        "report": report
    })
