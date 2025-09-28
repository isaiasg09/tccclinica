from django.urls import path

from . import views

urlpatterns = [
    path("", views.listar_pacientes, name="listar_pacientes"),
    path("<int:pk>/", views.detalhar_paciente, name="detalhar_paciente"),
    path("novo/", views.novo_paciente, name="novo_paciente"),
    path("<int:pk>/editar/", views.editar_paciente, name="editar_paciente"),
    path("<int:pk>/deletar/", views.deletar_paciente, name="deletar_paciente"),
]
