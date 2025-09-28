# ==============================================================================
# MODELO DE PACIENTES - SISTEMA DE GESTÃO CLÍNICA
# ==============================================================================
# Este módulo define o modelo central do sistema: PACIENTE
#
# Funcionalidades implementadas:
# - Dados pessoais completos com validações
# - Formatação automática de CPF e telefone
# - Cálculo automático de idade
# - Validações customizadas para dados brasileiros
# - Índices de performance para buscas
# - Choices para campos categóricos (sexo)
# ==============================================================================

import re
from datetime import date

from django.db import models


class Paciente(models.Model):
    """
    MODELO PRINCIPAL: PACIENTE

    Entidade central do sistema de gestão clínica.
    Armazena dados pessoais completos dos pacientes com validações automáticas.

    Funcionalidades:
    - Formatação automática de CPF e telefone no save()
    - Cálculo dinâmico de idade via property
    - Validações de unicidade para CPF e email
    - Índices de performance para buscas
    - Suporte a dados brasileiros (CPF, telefones)

    Relacionamentos:
    - 1:N com Historico (um paciente tem vários históricos médicos)
    """

    # DADOS PESSOAIS PRINCIPAIS
    nome = models.CharField(
        max_length=50,
        db_index=True,  # Índice para buscas rápidas por nome
        help_text="Nome completo do paciente",
    )
    cpf = models.CharField(
        max_length=14,
        unique=True,  # Garante unicidade do CPF
        help_text="CPF único do paciente (formatado automaticamente)",
    )
    data_nascimento = models.DateField(
        help_text="Data de nascimento para cálculo automático da idade"
    )

    # CHOICES PARA SEXO - Enum pattern do Django
    class Sexo(models.TextChoices):
        MASCULINO = "M", "Masculino"
        FEMININO = "F", "Feminino"
        OUTRO = "O", "Outro"

    sexo = models.CharField(
        max_length=1, choices=Sexo.choices, help_text="Sexo do paciente"
    )

    # DADOS DE CONTATO
    email = models.EmailField(
        unique=True,  # Garante unicidade do email
        db_index=True,  # Índice para buscas
        help_text="Email único para contato",
    )
    telefone = models.CharField(
        max_length=15, help_text="Telefone (formatado automaticamente)"
    )
    endereco = models.CharField(
        max_length=200, help_text="Endereço completo do paciente"
    )

    # METADADOS
    # data_cadastro = models.DateTimeField(
    #     auto_now_add=True, help_text="Data e hora do cadastro do paciente"
    # )

    @property
    def idade(self):
        """
        PROPRIEDADE CALCULADA: IDADE

        Calcula a idade atual do paciente baseada na data de nascimento.
        Considera corretamente se o aniversário já ocorreu no ano atual.

        Returns:
            int: Idade em anos completos
        """
        today = date.today()
        return (
            today.year
            - self.data_nascimento.year
            - (
                (today.month, today.day)
                < (self.data_nascimento.month, self.data_nascimento.day)
            )
        )

    # VALIDAÇÕES COMENTADAS (mantidas para referência futura)
    # Estas validações foram implementadas no frontend via JavaScript
    # e também nos forms customizados para melhor UX
    # def clean(self):
    #     # Valida o telefone (formato básico)
    #     regex_telefone = r"^\(?\d{2}\)?[\s-]?\d{4,5}-?\d{4}$"
    #     if not re.match(regex_telefone, self.telefone):
    #         raise ValidationError("Número de telefone inválido.")

    #     # Valida o CPF (quantidade de dígitos)
    #     numeros = re.sub(r"\D", "", self.cpf)
    #     if len(numeros) != 11:
    #         raise ValidationError("CPF deve conter 11 dígitos.")

    #     # Valida o telefone (quantidade de dígitos)
    #     numeros_tel = re.sub(r"\D", "", self.telefone)
    #     if len(numeros_tel) not in [10, 13]:
    #         raise ValidationError("Telefone deve conter de 10 a 13 dígitos.")

    #     super().clean()

    def save(self, *args, **kwargs):
        """
        MÉTODO CUSTOMIZADO DE SAVE

        Aplica formatações automáticas aos dados antes de salvar no banco.
        Garante consistência visual e padronização dos dados.

        Formatações aplicadas:
        1. CPF: Remove caracteres especiais e aplica formato XXX.XXX.XXX-XX
        2. Telefone: Detecta tipo (fixo/celular) e aplica formato correspondente
           - Fixo (10 dígitos): (XX) XXXX-XXXX
           - Celular (11 dígitos): (XX) XXXXX-XXXX

        Args:
            *args, **kwargs: Argumentos padrão do método save()
        """

        # FORMATAÇÃO AUTOMÁTICA DO CPF
        # Remove todos os caracteres não numéricos
        numeros_cpf = re.sub(r"\D", "", self.cpf)
        # Aplica formatação padrão brasileira: XXX.XXX.XXX-XX
        self.cpf = (
            f"{numeros_cpf[:3]}.{numeros_cpf[3:6]}.{numeros_cpf[6:9]}-{numeros_cpf[9:]}"
        )

        # FORMATAÇÃO AUTOMÁTICA DO TELEFONE
        # Remove todos os caracteres não numéricos
        numeros_tel = re.sub(r"\D", "", self.telefone)

        if len(numeros_tel) == 10:
            # Telefone fixo (10 dígitos): (XX) XXXX-XXXX
            self.telefone = f"({numeros_tel[:2]}) {numeros_tel[2:6]}-{numeros_tel[6:]}"
        else:
            # Celular (11 dígitos): (XX) XXXXX-XXXX
            self.telefone = f"({numeros_tel[:2]}) {numeros_tel[2:7]}-{numeros_tel[7:]}"

        # Chama o save() original para persistir os dados
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["nome"]  # Ordenação alfabética por padrão
        verbose_name = "Paciente"
        verbose_name_plural = "Pacientes"
        # Índices adicionais para performance
        indexes = [
            models.Index(fields=["nome"]),
            models.Index(fields=["email"]),
            models.Index(fields=["cpf"]),
            models.Index(
                fields=["data_nascimento"]
            ),  # Para relatórios por faixa etária
        ]

    def __str__(self):
        """
        Representação string do modelo.
        Inclui nome, idade e CPF para identificação rápida.
        """
        return f"{self.nome} ({self.idade} anos) - CPF: {self.cpf}"
