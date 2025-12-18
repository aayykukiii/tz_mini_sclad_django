from django.shortcuts import render, redirect
from django.core.exceptions import ValidationError

from . import crud


def products_list(request):
	products = crud.list_products().order_by('id')
	return render(request, 'warehouse/list.html', {
		'products': products,
	})


def product_create(request):
	error = None

	if request.method == 'POST':
		name = request.POST.get('name', '').strip()
		stock = request.POST.get('stock', '').strip()
		purchase_price = request.POST.get('purchase_price', '').strip()
		sale_price = request.POST.get('sale_price', '').strip()

		# ❗ ЖЁСТКАЯ ПРОВЕРКА ПУСТЫХ ПОЛЕЙ
		if not name or not purchase_price or not sale_price:
			error = 'Заполните все обязательные поля'
		else:
			try:
				crud.create_product(
					name=name,
					stock=stock or 0,
					purchase_price=purchase_price,
					sale_price=sale_price,
				)
				return redirect('products_list')
			except ValidationError as e:
				error = e.messages[0]

	return render(request, 'warehouse/form.html', {
		'is_create': True,
		'error': error,
		'product': {
			'name': '',
			'stock': '',
			'purchase_price': '',
			'sale_price': '',
		}
	})


def product_update(request, pk: int):
	product = crud.get_product(pk=pk)
	if not product:
		return redirect('products_list')

	error = None

	if request.method == 'POST':
		try:
			crud.update_product(
				pk=pk,
				name=request.POST.get('name', '').strip(),
				stock=request.POST.get('stock', 0),
				purchase_price=request.POST.get('purchase_price'),
				sale_price=request.POST.get('sale_price'),
			)
			return redirect('products_list')
		except ValidationError as e:
			error = e.messages[0]

	return render(request, 'warehouse/form.html', {
		'is_create': False,
		'error': error,
		'product': product,
	})


def product_delete(request, pk: int):
	if request.method == 'POST':
		try:
			crud.delete_product(pk=pk)
		except Exception:
			pass
	return redirect('products_list')



def surprise(request):
    return render(request, 'base/surprise.html')