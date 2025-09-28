from django import forms

from .models import Alergia, Diagnostico, Doenca, Medicamento, TipoConsulta


class MedicamentoForm(forms.ModelForm):
    class Meta:
        model = Medicamento
        fields = ["nome", "principio_ativo", "dosagem", "laboratorio", "ativo"]
        widgets = {
            "nome": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: Paracetamol"}
            ),
            "principio_ativo": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: Acetaminofeno"}
            ),
            "dosagem": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: 500mg"}
            ),
            "laboratorio": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: EMS"}
            ),
            "ativo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "nome": "Nome do Medicamento",
            "principio_ativo": "Princípio Ativo",
            "dosagem": "Dosagem",
            "laboratorio": "Laboratório",
            "ativo": "Medicamento ativo",
        }


class TipoConsultaForm(forms.ModelForm):
    class Meta:
        model = TipoConsulta
        fields = ["nome", "descricao", "cor", "ativo"]
        widgets = {
            "nome": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: Consulta de Rotina"}
            ),
            "descricao": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "cor": forms.TextInput(attrs={"type": "color", "class": "form-control"}),
            "ativo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "nome": "Nome do Tipo",
            "descricao": "Descrição",
            "cor": "Cor de Identificação",
            "ativo": "Tipo ativo",
        }


class DiagnosticoForm(forms.ModelForm):
    class Meta:
        model = Diagnostico
        fields = ["codigo_cid", "nome", "categoria", "descricao", "ativo"]
        widgets = {
            "codigo_cid": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: J06.9"}
            ),
            "nome": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ex: Infecção respiratória",
                }
            ),
            "categoria": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: Respiratória"}
            ),
            "descricao": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "ativo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "codigo_cid": "Código CID-10",
            "nome": "Nome do Diagnóstico",
            "categoria": "Categoria",
            "descricao": "Descrição",
            "ativo": "Diagnóstico ativo",
        }


class AlergiaForm(forms.ModelForm):
    class Meta:
        model = Alergia
        fields = ["nome", "tipo", "gravidade", "observacoes", "ativo"]
        widgets = {
            "nome": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: Amendoim"}
            ),
            "tipo": forms.Select(attrs={"class": "form-control"}),
            "gravidade": forms.Select(attrs={"class": "form-control"}),
            "observacoes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "ativo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "nome": "Nome da Alergia",
            "tipo": "Tipo de Alergia",
            "gravidade": "Gravidade",
            "observacoes": "Observações",
            "ativo": "Alergia ativa",
        }


class DoencaForm(forms.ModelForm):
    class Meta:
        model = Doenca
        fields = ["codigo_cid", "nome", "categoria", "eh_cronica", "descricao", "ativo"]
        widgets = {
            "codigo_cid": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: E10"}
            ),
            "nome": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: Diabetes mellitus"}
            ),
            "categoria": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: Endócrina"}
            ),
            "eh_cronica": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "descricao": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "ativo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "codigo_cid": "Código CID-10",
            "nome": "Nome da Doença",
            "categoria": "Categoria",
            "eh_cronica": "É uma doença crônica?",
            "descricao": "Descrição",
            "ativo": "Doença ativa",
        }
