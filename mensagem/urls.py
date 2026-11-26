from django.urls import path
from .views import mensagemListCreateView, mensagemDetailView


urlpatterns = [
    path('mensagem/', mensagemListCreateView.as_view(), name='mensagem-list'),
    path('mensagem/<int:pk>/', mensagemDetailView.as_view(), name='mensagem-detail'),
]