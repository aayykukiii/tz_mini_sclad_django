from typing import Optional, Dict, Any, List, Union
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.db.models import F, QuerySet

from .models import Product


def create_product(name: str, purchase_price, sale_price, stock: int = 0) -> Product:
	"""Создать продукт с валидацией цен и запаса"""
	if not name:
		raise ValidationError('name required')

	try:
		purchase_price = Decimal(str(purchase_price))
		sale_price = Decimal(str(sale_price))
	except (InvalidOperation, TypeError):
		raise ValidationError('invalid price')

	if purchase_price < 0 or sale_price < 0:
		raise ValidationError('price must be >= 0')

	stock = int(stock or 0)
	if stock < 0:
		raise ValidationError('stock must be >= 0')

	return Product.objects.create(
		name=name,
		stock=stock,
		purchase_price=purchase_price,
		sale_price=sale_price,
	)


def get_product(pk: int = None, **filters) -> Optional[Product]:
	"""Вернуть один Product по pk или фильтрам, или None"""
	if pk is not None:
		try:
			return Product.objects.get(pk=pk)
		except Product.DoesNotExist:
			return None

	qs = Product.objects.filter(**filters) if filters else Product.objects.all()
	return qs.first()


def list_products(
	filters: Dict[str, Any] = None,
	order_by: Union[str, List[str]] = None,
) -> QuerySet:
	"""
	Вернуть QuerySet продуктов.
	ВАЖНО: QuerySet НЕ преобразуем в list —
	это нужно для корректной работы шаблонов и ORM.
	"""
	qs = Product.objects.all()

	if filters:
		qs = qs.filter(**filters)

	if order_by:
		if isinstance(order_by, (list, tuple)):
			qs = qs.order_by(*order_by)
		else:
			qs = qs.order_by(order_by)

	return qs


def update_product(pk: int, **changes) -> Optional[Product]:
	"""Обновить продукт"""
	allowed = {'name', 'stock', 'purchase_price', 'sale_price'}

	try:
		prod = Product.objects.get(pk=pk)
	except Product.DoesNotExist:
		return None

	data = {}
	for k, v in changes.items():
		if k in allowed:
			data[k] = v

	if 'stock' in data:
		try:
			data['stock'] = int(data['stock'])
		except (TypeError, ValueError):
			raise ValidationError('invalid stock')
		if data['stock'] < 0:
			raise ValidationError('stock must be >= 0')

	for price_field in ('purchase_price', 'sale_price'):
		if price_field in data:
			try:
				data[price_field] = Decimal(str(data[price_field]))
			except (InvalidOperation, TypeError):
				raise ValidationError('invalid price')
			if data[price_field] < 0:
				raise ValidationError('price must be >= 0')

	for k, v in data.items():
		setattr(prod, k, v)

	prod.save()
	return prod


def delete_product(pk: int) -> bool:
	"""Удалить продукт"""
	deleted, _ = Product.objects.filter(pk=pk).delete()
	return deleted > 0


def adjust_stock(pk: int, delta: int) -> Optional[Product]:
	"""Изменить stock на delta, не допуская отрицательного остатка"""
	try:
		delta = int(delta)
	except (TypeError, ValueError):
		raise ValidationError('invalid delta')

	if delta < 0:
		updated = Product.objects.filter(
			pk=pk,
			stock__gte=abs(delta)
		).update(stock=F('stock') + delta)
	else:
		updated = Product.objects.filter(pk=pk).update(stock=F('stock') + delta)

	if not updated:
		return None

	return Product.objects.get(pk=pk)
