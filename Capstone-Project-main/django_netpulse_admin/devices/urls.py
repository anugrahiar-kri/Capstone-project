from django.urls import path
from devices import views

app_name = 'devices'

urlpatterns = [
    path('', views.overview, name='overview'),
    path('devices/', views.device_list, name='device_list'),
]
