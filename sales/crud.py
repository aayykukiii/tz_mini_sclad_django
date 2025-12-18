from typing import Optional, Dict, Any, List, Union
from django.db import transaction
from django.db.models import F

from .models import Sale
from warehouse.models import Product


def create_sale(product_pk: int, quantity: int) -> Optional[Sale]:
	"""Создать продажу и уменьшить `Product.stock` на `quantity`.

	Возвращает созданный `Sale` или `None`, если товара нет в нужном количестве.
	"""
	with transaction.atomic():
		updated = Product.objects.filter(pk=product_pk, stock__gte=quantity).update(
			stock=F('stock') - int(quantity)
		)
		if not updated:
			return None
		sale = Sale.objects.create(product_id=product_pk, quantity=quantity)
		return sale


def get_sale(pk: int = None, **filters) -> Optional[Sale]:
	if pk is not None:
		try:
			return Sale.objects.get(pk=pk)
		except Sale.DoesNotExist:
			return None
	qs = Sale.objects.filter(**filters) if filters else Sale.objects.all()
	return qs.first()


def list_sales(filters: Dict[str, Any] = None,
			   order_by: Union[str, List[str]] = None,
			   limit: int = None,
			   offset: int = 0):
	qs = Sale.objects.select_related('product').all()
	if filters:
		qs = qs.filter(**filters)
	if order_by:
		if isinstance(order_by, (list, tuple)):
			qs = qs.order_by(*order_by)
		else:
			qs = qs.order_by(order_by)
	if limit is not None:
		qs = qs[offset: offset + limit]
	elif offset:
		qs = qs[offset:]
	return list(qs)


def update_sale(pk: int, **changes) -> Optional[Sale]:
	"""Обновить Sale и скорректировать запасы товаров при изменении количества или товара

	если недостаточно запаса возвращает None и откатывает изменения
	"""
	with transaction.atomic():
		try:
			sale = Sale.objects.select_for_update().get(pk=pk)
		except Sale.DoesNotExist:
			return None

		old_qty = sale.quantity
		old_product_id = sale.product_id

		# Determine new product id
		new_product = changes.get('product')
		new_product_id = None
		if new_product is not None:
			# allow passing either instance or pk
			new_product_id = getattr(new_product, 'pk', None) or int(new_product)
		elif 'product_id' in changes:
			new_product_id = int(changes['product_id'])
		else:
			new_product_id = old_product_id

		new_qty = int(changes.get('quantity', old_qty))

		# If product changed, restore stock to old product and try deduct from new product
		if new_product_id != old_product_id:
			# restore old stock
			Product.objects.filter(pk=old_product_id).update(stock=F('stock') + old_qty)
			# try deduct from new product
			deducted = Product.objects.filter(pk=new_product_id, stock__gte=new_qty).update(stock=F('stock') - new_qty)
			if not deducted:
				# rollback by raising -> transaction.atomic will rollback
				return None
		else:
			# Same product: compute delta and adjust
			delta = new_qty - old_qty
			if delta > 0:
				deducted = Product.objects.filter(pk=old_product_id, stock__gte=delta).update(stock=F('stock') - delta)
				if not deducted:
					return None
			elif delta < 0:
				Product.objects.filter(pk=old_product_id).update(stock=F('stock') + abs(delta))

		# Apply changes to sale
		for k, v in changes.items():
			if k == 'product':
				setattr(sale, 'product_id', new_product_id)
			else:
				setattr(sale, k, v)
		sale.save()
		return sale


def delete_sale(pk: int) -> bool:
	"""Удалить `Sale` и вернуть проданное количество обратно в `Product.stock`."""
	with transaction.atomic():
		try:
			sale = Sale.objects.select_for_update().get(pk=pk)
		except Sale.DoesNotExist:
			return False
		Product.objects.filter(pk=sale.product_id).update(stock=F('stock') + sale.quantity)
		deleted, _ = Sale.objects.filter(pk=pk).delete()
		return deleted > 0
