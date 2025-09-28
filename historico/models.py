# ==============================================================================
# MODELOS DO SISTEMA DE HISTÓRICO MÉDICO
# ==============================================================================
# Este módulo define as entidades do sistema de prontuário eletrônico:
#
# HISTORICO: Registro principal de cada consulta médica
# - Dados da consulta (data, tipo, descrição, diagnóstico)
# - Campos de histórico clínico (doenças, alergias, tratamentos)
# - Controles de auditoria (usuário, timestamps)
#
# MEDICAMENTOPRESCRITO: Prescrições médicas detalhadas
# - Relacionamento 1:N com Historico
# - Dados completos (medicamento, dosagem, frequência, duração)
#
# DOENCAPREVIA: Registro de doenças do paciente
# - Permite múltiplas doenças por consulta
# - Importante para acompanhamento longitudinal
#
# ALERGIAREGISTRADA: Alergias identificadas
# - Crítico para segurança na prescrição
# - Sistema de alertas (futuro)
# ==============================================================================

from django.conf import settings
from django.db import models

from pacientes.models import Paciente


class Historico(models.Model):
    """
    MODELO PRINCIPAL: HISTÓRICO MÉDICO

    Representa um atendimento/consulta médica completa.
    Núcleo central do sistema de prontuário eletrônico.

    Relacionamentos:
    - N:1 com Paciente (um paciente tem vários históricos)
    - 1:N com MedicamentoPrescrito (um histórico tem vários medicamentos)
    - 1:N com DoencaPrevia (um histórico registra várias doenças)
    - 1:N com AlergiaRegistrada (um histórico registra várias alergias)
    - N:1 com User (rastreabilidade de quem criou)

    Proteção de dados:
    - PROTECT em paciente (não permite deletar paciente com históricos)
    - SET_NULL em usuário (preserva histórico se usuário for deletado)
    """

    # RELACIONAMENTO PRINCIPAL
    paciente = models.ForeignKey(
        Paciente,
        on_delete=models.PROTECT,  # Protege: não deleta paciente com históricos
        related_name="historicos",
    )

    # DADOS DA CONSULTA ATUAL
    data_consulta = models.DateTimeField()
    tipo_consulta = models.CharField(
        max_length=100,
        blank=True,
        help_text="Ex: Consulta de rotina, Emergência, Retorno",
    )
    descricao = models.TextField(help_text="Descrição detalhada da consulta")
    diagnostico = models.TextField(
        blank=True, help_text="Diagnóstico médico ou suspeita clínica"
    )

    # CAMPOS DE HISTÓRICO CLÍNICO (campos legados - mantidos para compatibilidade)
    # Nota: Novos sistemas usam os relacionamentos específicos abaixo
    doencas = models.TextField(blank=True, help_text="Doenças prévias")
    alergias = models.TextField(blank=True, help_text="Alergias conhecidas")
    tratamentos_anteriores = models.TextField(
        blank=True, help_text="Tratamentos já realizados"
    )
    observacoes = models.TextField(blank=True, help_text="Observações gerais")

    # CAMPOS DE CONTROLE E AUDITORIA
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,  # Preserva histórico se usuário for deletado
        null=True,
    )

    class Meta:
        ordering = ["-criado_em"]  # Mais recentes primeiro
        # Índices para performance
        indexes = [
            models.Index(fields=["paciente", "-data_consulta"]),
            models.Index(fields=["usuario", "-criado_em"]),
            models.Index(fields=["-data_consulta"]),
        ]
        verbose_name = "Histórico Médico"
        verbose_name_plural = "Históricos Médicos"

    def __str__(self):
        return f"Consulta de {self.paciente.nome} em {self.data_consulta.strftime('%d/%m/%Y')}"


class MedicamentoPrescrito(models.Model):
    """
    MODELO: MEDICAMENTO PRESCRITO

    Detalha cada medicamento prescrito em uma consulta.
    Suporta prescrições múltiplas e complexas por consulta.

    Campos detalhados para precisão médica:
    - medicamento: Nome do medicamento (livre ou da lista cadastrada)
    - dosagem: Quantidade por dose (ex: "500mg", "2 comprimidos")
    - frequencia: Intervalo de administração (ex: "3x ao dia", "8/8h")
    - duracao: Tempo de tratamento (ex: "7 dias", "contínuo")
    - observacoes: Instruções especiais

    Relacionamento:
    - N:1 com Historico via related_name='medicamentos_prescritos'
    """

    historico = models.ForeignKey(
        Historico,
        on_delete=models.CASCADE,  # Remove medicamentos se histórico for deletado
        related_name="medicamentos_prescritos",
    )
    medicamento = models.CharField(max_length=200, help_text="Nome do medicamento")
    dosagem = models.CharField(
        max_length=100, blank=True, help_text="Ex: 500mg, 2 comprimidos"
    )
    frequencia = models.CharField(
        max_length=100, blank=True, help_text="Ex: 3x ao dia, De 8 em 8 horas"
    )
    duracao = models.CharField(
        max_length=100, blank=True, help_text="Ex: 7 dias, 2 semanas"
    )
    observacoes = models.TextField(
        blank=True, help_text="Observações sobre o medicamento"
    )

    class Meta:
        ordering = ["medicamento"]
        verbose_name = "Medicamento Prescrito"
        verbose_name_plural = "Medicamentos Prescritos"

    def __str__(self):
        """
        Representação completa da prescrição.
        Útil para relatórios e visualizações.
        """
        return f"{self.medicamento} - {self.dosagem} - {self.frequencia}"


class DoencaPrevia(models.Model):
    """
    MODELO: DOENÇA PRÉVIA

    Registra doenças identificadas no paciente.
    Permite acompanhamento longitudinal e alertas clínicos.

    Funcionalidades:
    - Múltiplas doenças por consulta
    - Histórico acumulativo do paciente
    - Base para alertas e protocolos específicos

    Relacionamento:
    - N:1 com Historico via related_name='doencas_previas'
    """

    historico = models.ForeignKey(
        Historico, on_delete=models.CASCADE, related_name="doencas_previas"
    )
    nome = models.CharField(max_length=200, help_text="Nome da doença")

    class Meta:
        ordering = ["nome"]
        verbose_name = "Doença Prévia"
        verbose_name_plural = "Doenças Prévias"

    def __str__(self):
        return self.nome


class AlergiaRegistrada(models.Model):
    """
    MODELO: ALERGIA REGISTRADA

    Registra alergias identificadas no paciente.
    Crítico para segurança na prescrição de medicamentos.

    Funcionalidades:
    - Múltiplas alergias por consulta
    - Base para sistema de alertas de segurança
    - Histórico cumulativo para referência médica

    Relacionamento:
    - N:1 com Historico via related_name='alergias_registradas'
    """

    historico = models.ForeignKey(
        Historico, on_delete=models.CASCADE, related_name="alergias_registradas"
    )
    nome = models.CharField(max_length=200, help_text="Nome da alergia")

    class Meta:
        ordering = ["nome"]
        verbose_name = "Alergia Registrada"
        verbose_name_plural = "Alergias Registradas"

    def __str__(self):
        return self.nome
