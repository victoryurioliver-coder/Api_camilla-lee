from django.urls import path
from .views import DepoimentoListCreateView, DepoimentoDetailView


urlpatterns = [
    path('depoimentos/', DepoimentoListCreateView.as_view(), name='depoimento-list'),
    path('depoimentos/<int:pk>/', DepoimentoDetailView.as_view(), name='depoimento-detail'),
]