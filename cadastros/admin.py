from django.contrib import admin

from .models import Alergia, Diagnostico, Doenca, Medicamento, TipoConsulta


@admin.register(Medicamento)
class MedicamentoAdmin(admin.ModelAdmin):
    list_display = [
        "nome",
        "principio_ativo",
        "dosagem",
        "laboratorio",
        "ativo",
        "criado_em",
    ]
    list_filter = ["ativo", "laboratorio", "criado_em"]
    search_fields = ["nome", "principio_ativo", "laboratorio"]
    list_editable = ["ativo"]
    ordering = ["nome"]


@admin.register(TipoConsulta)
class TipoConsultaAdmin(admin.ModelAdmin):
    list_display = ["nome", "cor", "ativo", "criado_em"]
    list_filter = ["ativo", "criado_em"]
    search_fields = ["nome", "descricao"]
    list_editable = ["ativo", "cor"]
    ordering = ["nome"]


@admin.register(Diagnostico)
class DiagnosticoAdmin(admin.ModelAdmin):
    list_display = ["nome", "codigo_cid", "categoria", "ativo", "criado_em"]
    list_filter = ["ativo", "categoria", "criado_em"]
    search_fields = ["nome", "codigo_cid", "categoria"]
    list_editable = ["ativo"]
    ordering = ["nome"]


@admin.register(Alergia)
class AlergiaAdmin(admin.ModelAdmin):
    list_display = ["nome", "tipo", "gravidade", "ativo", "criado_em"]
    list_filter = ["ativo", "tipo", "gravidade", "criado_em"]
    search_fields = ["nome", "observacoes"]
    list_editable = ["ativo"]
    ordering = ["nome"]


@admin.register(Doenca)
class DoencaAdmin(admin.ModelAdmin):
    list_display = [
        "nome",
        "codigo_cid",
        "categoria",
        "eh_cronica",
        "ativo",
        "criado_em",
    ]
    list_filter = ["ativo", "eh_cronica", "categoria", "criado_em"]
    search_fields = ["nome", "codigo_cid", "categoria"]
    list_editable = ["ativo", "eh_cronica"]
    ordering = ["nome"]
