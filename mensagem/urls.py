from django.urls import path

from .views import MensagemDetailView, MensagemListCreateView

urlpatterns = [
    path("mensagem/", MensagemListCreateView.as_view(), name="mensagem-list"),
    path("mensagem/<int:pk>/", MensagemDetailView.as_view(), name="mensagem-detail"),
]
