from django.urls import path

from . import views

urlpatterns = [
    path("", views.lista_historicos_geral, name="lista_historicos_geral"),
    path("<int:paciente_id>/", views.lista_historicos, name="lista_historicos"),
    path("<int:paciente_id>/novo/", views.novo_historico, name="novo_historico"),
    path(
        "detalhar/<int:historico_id>/",
        views.detalhar_historico,
        name="detalhar_historico",
    ),
    path("editar/<int:historico_id>/", views.editar_historico, name="editar_historico"),
    path(
        "deletar/<int:historico_id>/", views.deletar_historico, name="deletar_historico"
    ),
    path(
        "api/deletar/<int:historico_id>/",
        views.api_deletar_historico,
        name="api_deletar_historico",
    ),
]
