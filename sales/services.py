from django.db import transaction
from django.core.exceptions import ValidationError
from warehouse.models import Product
from .models import Sale
from datetime import datetime
from django.db.models import Sum, F
from .models import Sale

#создаем продажи
def create_sale(product_id: int, quantity: int):

    with transaction.atomic():

        # Находим товар
        product = Product.objects.select_for_update().get(id=product_id)

        # Проверка остатков
        if quantity > product.stock:
            raise ValidationError("Нельзя продать больше, чем есть на складе")

        # Создаём продажу
        sale = Sale.objects.create(
            product=product,
            quantity=quantity
        )

        # Уменьшаем остаток
        product.stock -= quantity
        product.save()

        return sale






def get_profit_report(date_from: datetime, date_to: datetime):
    # Возвращает отчёт по прибыли за период
    sales = Sale.objects.filter(sold_at__date__gte=date_from, sold_at__date__lte=date_to)

    # Количество проданных товаров
    items_sold = sales.aggregate(total=Sum('quantity'))['total'] or 0

    # Количество продаж (записей)
    sales_count = sales.count()

    # Общая выручка
    revenue = sales.aggregate(
        total=Sum(F('quantity') * F('product__sale_price'))
    )['total'] or 0

    # Общая себестоимость
    cost = sales.aggregate(
        total=Sum(F('quantity') * F('product__purchase_price'))
    )['total'] or 0

    # Чистая прибыль
    profit = revenue - cost

    return {
        'items_sold': items_sold,
        'sales_count': sales_count,
        'revenue': revenue,
        'cost': cost,
        'profit': profit,
    }
