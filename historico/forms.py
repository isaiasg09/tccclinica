from django import forms

from .models import Historico, MedicamentoPrescrito


class HistoricoForm(forms.ModelForm):
    # Define o formato aceito para data_consulta
    data_consulta = forms.DateTimeField(
        input_formats=["%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S"],
        widget=forms.DateTimeInput(
            attrs={
                "type": "datetime-local",
                "class": "form-control",
            },
            format="%Y-%m-%dT%H:%M",
        ),
    )

    class Meta:
        model = Historico
        fields = [
            "data_consulta",
            "tipo_consulta",
            "descricao",
            "diagnostico",
            "doencas",
            "alergias",
            "tratamentos_anteriores",
            "observacoes",
        ]
        widgets = {
            "tipo_consulta": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Digite o tipo de consulta (ex: Rotina, Emergência)",
                    "list": "tipos_consulta",
                }
            ),
            "descricao": forms.Textarea(
                attrs={"class": "form-control large", "rows": 5}
            ),
            "diagnostico": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Digite o diagnóstico",
                    "list": "diagnosticos",
                }
            ),
            "doencas": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Digite as doenças prévias",
                }
            ),
            "alergias": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 2,
                    "placeholder": "Digite as alergias conhecidas",
                }
            ),
            "tratamentos_anteriores": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
            "observacoes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
        labels = {
            "data_consulta": "Data da Consulta",
            "tipo_consulta": "Tipo de Consulta",
            "descricao": "Descrição da Consulta",
            "diagnostico": "Diagnóstico",
            "doencas": "Doenças Prévias",
            "alergias": "Alergias",
            "tratamentos_anteriores": "Tratamentos Anteriores",
            "observacoes": "Observações Adicionais",
        }


class MedicamentoPrescritoForm(forms.ModelForm):
    class Meta:
        model = MedicamentoPrescrito
        fields = ["medicamento", "dosagem", "frequencia", "duracao", "observacoes"]
        widgets = {
            "medicamento": forms.TextInput(
                attrs={
                    "class": "form-control medicamento-input",
                    "placeholder": "Digite o nome do medicamento",
                }
            ),
            "dosagem": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ex: 500mg, 2 comprimidos",
                }
            ),
            "frequencia": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ex: 3x ao dia, De 8 em 8 horas",
                }
            ),
            "duracao": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ex: 7 dias, 2 semanas",
                }
            ),
            "observacoes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 2,
                    "placeholder": "Observações sobre o medicamento (opcional)",
                }
            ),
        }
        labels = {
            "medicamento": "Medicamento",
            "dosagem": "Dosagem",
            "frequencia": "Frequência",
            "duracao": "Duração",
            "observacoes": "Observações",
        }
