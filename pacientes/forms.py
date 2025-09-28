# ==============================================================================
# FORMULÁRIOS DO SISTEMA DE PACIENTES
# ==============================================================================
# Este módulo define formulários customizados para o modelo Paciente.
#
# Funcionalidades implementadas:
# - ModelForm com widgets Bootstrap personalizados
# - Validação customizada de CPF (unicidade e formato)
# - Formatação automática de telefone
# - Pré-processamento de dados para exibição
# - Limpeza e normalização de dados de entrada
# ==============================================================================

from django import forms
from django.db import models

from .models import Paciente


class PacienteForm(forms.ModelForm):
    """
    FORMULÁRIO CUSTOMIZADO PARA PACIENTE

    Extend ModelForm com validações específicas e widgets estilizados.
    Implementa lógica de formatação e validação para dados brasileiros.

    Funcionalidades:
    - Widgets Bootstrap 5 para todos os campos
    - Placeholders informativos
    - Validação de CPF único no sistema
    - Formatação automática de telefone
    - Tratamento especial para campo de data
    """

    class Meta:
        model = Paciente
        fields = "__all__"  # Inclui todos os campos do modelo

        # WIDGETS CUSTOMIZADOS COM BOOTSTRAP 5
        widgets = {
            "nome": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Digite o nome completo"}
            ),
            "cpf": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "000.000.000-00"}
            ),
            "data_nascimento": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}, format="%Y-%m-%d"
            ),
            "sexo": forms.Select(attrs={"class": "form-control"}),
            "email": forms.EmailInput(
                attrs={"class": "form-control", "placeholder": "email@exemplo.com"}
            ),
            "telefone": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "(00) 00000-0000"}
            ),
            "endereco": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Rua, número, bairro, cidade",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        """
        INICIALIZAÇÃO CUSTOMIZADA DO FORMULÁRIO

        Aplica formatações específicas para campos especiais na edição.
        Garante que dados existentes sejam exibidos corretamente.

        Args:
            *args, **kwargs: Argumentos padrão do ModelForm
        """
        super().__init__(*args, **kwargs)

        # FORMATAÇÃO DA DATA PARA CAMPO HTML5 DATE
        # Garante compatibilidade com input type="date"
        if self.instance.pk and self.instance.data_nascimento:
            self.fields["data_nascimento"].widget.attrs["value"] = (
                self.instance.data_nascimento.strftime("%Y-%m-%d")
            )

        # FORMATAÇÃO DO TELEFONE PARA EXIBIÇÃO NA EDIÇÃO
        # Aplica formatação visual sem afetar os dados armazenados
        if self.instance.pk and self.instance.telefone:
            import re

            # Remove formatação existente
            telefone_numeros = re.sub(r"\D", "", self.instance.telefone)

            # Aplica formatação baseada no número de dígitos
            if len(telefone_numeros) == 10:
                # Telefone fixo: (XX) XXXX-XXXX
                telefone_formatado = f"({telefone_numeros[:2]}) {telefone_numeros[2:6]}-{telefone_numeros[6:]}"
            elif len(telefone_numeros) == 11:
                # Celular: (XX) XXXXX-XXXX
                telefone_formatado = f"({telefone_numeros[:2]}) {telefone_numeros[2:7]}-{telefone_numeros[7:]}"
            else:
                # Mantém formato original se não reconhecido
                telefone_formatado = self.instance.telefone

            self.fields["telefone"].initial = telefone_formatado

    def clean_cpf(self):
        """
        VALIDAÇÃO CUSTOMIZADA DO CPF

        Implementa validação de unicidade e formato para CPF brasileiro.
        Remove formatação e verifica se já existe no sistema.

        Lógica:
        1. Remove todos os caracteres não numéricos
        2. Verifica unicidade considerando ambos os formatos (com/sem máscara)
        3. Exclui o próprio registro em caso de edição
        4. Retorna CPF limpo para processamento posterior

        Returns:
            str: CPF sem formatação (apenas números)

        Raises:
            ValidationError: Se CPF já existir no sistema
        """
        cpf = self.cleaned_data.get("cpf")
        if cpf:
            import re

            # Remove toda formatação (pontos, hífens, espaços)
            cpf_limpo = re.sub(r"\D", "", cpf)

            # VALIDAÇÃO DE UNICIDADE
            if cpf_limpo:
                # Gera versão formatada para busca dupla
                cpf_formatado = (
                    f"{cpf_limpo[:3]}.{cpf_limpo[3:6]}.{cpf_limpo[6:9]}-{cpf_limpo[9:]}"
                )

                # Busca por ambos os formatos (segurança extra)
                existing = Paciente.objects.filter(
                    models.Q(cpf=cpf_limpo) | models.Q(cpf=cpf_formatado)
                )

                # Exclui o próprio registro se estiver editando
                if self.instance.pk:
                    existing = existing.exclude(pk=self.instance.pk)

                # Verifica se já existe
                if existing.exists():
                    raise forms.ValidationError(
                        "Já existe um paciente cadastrado com este CPF."
                    )

            return cpf_limpo
        return cpf

    def clean_telefone(self):
        """
        LIMPEZA E NORMALIZAÇÃO DO TELEFONE

        Remove formatação do telefone para armazenamento padronizado.
        A formatação será aplicada automaticamente no método save() do modelo.

        Returns:
            str: Telefone sem formatação (apenas números)
        """
        telefone = self.cleaned_data.get("telefone")
        if telefone:
            import re

            # Remove toda formatação (parênteses, hífens, espaços)
            telefone_limpo = re.sub(r"\D", "", telefone)
            return telefone_limpo
        return telefone
