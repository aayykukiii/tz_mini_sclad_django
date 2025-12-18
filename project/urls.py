from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Товары
    path("products/", include("warehouse.urls")),

    # Продажи (ВАЖНО!)
    path("sales/", include("sales.urls")),  # ← ВОТ ЭТА СТРОКА ТВОЯ
]