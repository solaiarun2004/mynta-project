
from django.urls import path
from . import views

urlpatterns = [
    # Shop page
    path('', views.shop, name='shop'),
]
