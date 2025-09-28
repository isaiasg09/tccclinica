from django.urls import path

from . import views

urlpatterns = [
    # Index
    path("", views.index_cadastros, name="index_cadastros"),
    # Medicamentos
    path("medicamentos/", views.listar_medicamentos, name="listar_medicamentos"),
    path("medicamentos/novo/", views.criar_medicamento, name="criar_medicamento"),
    path(
        "medicamentos/<int:pk>/editar/",
        views.editar_medicamento,
        name="editar_medicamento",
    ),
    path(
        "medicamento/<int:id>/deletar/",
        views.deletar_medicamento,
        name="deletar_medicamento",
    ),
    # Tipos de Consulta
    path("tipos-consulta/", views.listar_tipos_consulta, name="listar_tipos_consulta"),
    path("tipos-consulta/novo/", views.criar_tipo_consulta, name="criar_tipo_consulta"),
    path(
        "tipos-consulta/<int:pk>/editar/",
        views.editar_tipo_consulta,
        name="editar_tipo_consulta",
    ),
    path(
        "tipos-consulta/<int:id>/deletar/",
        views.deletar_tipo_consulta,
        name="deletar_tipo_consulta",
    ),
    # Diagnósticos
    path("diagnosticos/", views.listar_diagnosticos, name="listar_diagnosticos"),
    path("diagnosticos/novo/", views.criar_diagnostico, name="criar_diagnostico"),
    path(
        "diagnosticos/<int:pk>/editar/",
        views.editar_diagnostico,
        name="editar_diagnostico",
    ),
    path(
        "diagnosticos/<int:id>/deletar/",
        views.deletar_diagnostico,
        name="deletar_diagnostico",
    ),
    # Alergias
    path("alergias/", views.listar_alergias, name="listar_alergias"),
    path("alergias/nova/", views.criar_alergia, name="criar_alergia"),
    path("alergias/<int:pk>/editar/", views.editar_alergia, name="editar_alergia"),
    path(
        "alergias/<int:id>/deletar/",
        views.deletar_alergia,
        name="deletar_alergia",
    ),
    # Doenças
    path("doencas/", views.listar_doencas, name="listar_doencas"),
    path("doencas/nova/", views.criar_doenca, name="criar_doenca"),
    path("doencas/<int:pk>/editar/", views.editar_doenca, name="editar_doenca"),
    path(
        "doencas/<int:id>/deletar/",
        views.deletar_doenca,
        name="deletar_doenca",
    ),
    # API
    path("api/", views.api_cadastros, name="api_cadastros"),
]
