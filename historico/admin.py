from django.contrib import admin

from .models import Historico, MedicamentoPrescrito


class MedicamentoPrescritoInline(admin.TabularInline):
    model = MedicamentoPrescrito
    extra = 1
    fields = ("medicamento", "dosagem", "frequencia", "duracao", "observacoes")


@admin.register(Historico)
class HistoricoAdmin(admin.ModelAdmin):
    list_display = ("paciente", "criado_em", "descricao")
    list_filter = ("criado_em",)
    search_fields = ("paciente__nome", "descricao")
    inlines = [MedicamentoPrescritoInline]


@admin.register(MedicamentoPrescrito)
class MedicamentoPrescritoAdmin(admin.ModelAdmin):
    list_display = ("historico", "medicamento", "dosagem", "frequencia", "duracao")
    list_filter = ("historico__data_consulta",)
    search_fields = ("medicamento", "historico__paciente__nome")
