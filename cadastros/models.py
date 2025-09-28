# ==============================================================================
# MODELOS DE DADOS - SISTEMA DE CADASTROS AUXILIARES
# ==============================================================================
# Este módulo define as entidades de apoio ao sistema clínico:
# - Medicamentos: Catálogo de medicamentos disponíveis
# - Tipos de Consulta: Categorização de consultas médicas  
# - Diagnósticos: Cadastro de diagnósticos com código CID-10
# - Alergias: Registro de alergias com classificação por tipo e gravidade
# - Doenças: Catálogo de doenças prévias com suporte a CID-10
#
# Todos os modelos implementam soft delete (campo 'ativo') e timestamp de criação
# ==============================================================================

from django.db import models


class Medicamento(models.Model):
    """
    MODELO: MEDICAMENTO
    
    Armazena informações completas sobre medicamentos disponíveis no sistema.
    Suporta tanto nome comercial quanto princípio ativo para flexibilidade.
    
    Campos principais:
    - nome: Nome comercial do medicamento (obrigatório)
    - principio_ativo: Substância ativa (opcional)
    - dosagem: Concentração/apresentação (opcional)
    - laboratorio: Fabricante (opcional)
    - ativo: Soft delete flag
    - criado_em: Timestamp automático
    """
    nome = models.CharField(
        max_length=200, 
        help_text="Nome comercial do medicamento"
    )
    principio_ativo = models.CharField(
        max_length=200, 
        blank=True, 
        help_text="Princípio ativo"
    )
    dosagem = models.CharField(
        max_length=100, 
        blank=True, 
        help_text="Ex: 500mg, 10ml"
    )
    laboratorio = models.CharField(
        max_length=100, 
        blank=True, 
        help_text="Laboratório fabricante"
    )
    # Soft delete - mantém registro no banco mas marca como inativo
    ativo = models.BooleanField(default=True)
    # Timestamp automático de criação
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]  # Ordenação alfabética por padrão
        verbose_name = "Medicamento"
        verbose_name_plural = "Medicamentos"
        # Índices para performance em buscas
        indexes = [
            models.Index(fields=['nome']),
            models.Index(fields=['ativo', 'nome']),
        ]

    def __str__(self):
        """
        Representação string do modelo.
        Inclui dosagem se disponível para melhor identificação.
        """
        if self.dosagem:
            return f"{self.nome} {self.dosagem}"
        return self.nome


class TipoConsulta(models.Model):
    """
    MODELO: TIPO DE CONSULTA
    
    Categoriza diferentes tipos de atendimento médico.
    Inclui campo de cor para diferenciação visual em calendários/dashboards.
    
    Campos principais:
    - nome: Descrição do tipo (ex: "Consulta de rotina", "Emergência")
    - descricao: Detalhes sobre o tipo de consulta
    - cor: Código hexadecimal para representação visual
    - ativo/criado_em: Controles padrão
    """
    nome = models.CharField(
        max_length=100, 
        help_text="Ex: Consulta de rotina, Emergência"
    )
    descricao = models.TextField(
        blank=True, 
        help_text="Descrição detalhada do tipo"
    )
    cor = models.CharField(
        max_length=7, 
        default="#007bff", 
        help_text="Cor em hexadecimal"
    )
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Tipo de Consulta"
        verbose_name_plural = "Tipos de Consulta"

    def __str__(self):
        return self.nome


class Diagnostico(models.Model):
    """
    MODELO: DIAGNÓSTICO MÉDICO
    
    Cataloga diagnósticos médicos com suporte ao padrão CID-10.
    Permite categorização e descrições detalhadas para precisão médica.
    
    Campos principais:
    - codigo_cid: Código oficial CID-10 (opcional)
    - nome: Denominação do diagnóstico (obrigatório)
    - categoria: Agrupamento por especialidade/área
    - descricao: Detalhes clínicos adicionais
    """
    codigo_cid = models.CharField(
        max_length=10, 
        blank=True, 
        help_text="Código CID-10"
    )
    nome = models.CharField(
        max_length=300, 
        help_text="Nome do diagnóstico"
    )
    categoria = models.CharField(
        max_length=100, 
        blank=True, 
        help_text="Categoria do diagnóstico"
    )
    descricao = models.TextField(
        blank=True, 
        help_text="Descrição detalhada"
    )
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Diagnóstico"
        verbose_name_plural = "Diagnósticos"
        # Índices para buscas por CID e nome
        indexes = [
            models.Index(fields=['codigo_cid']),
            models.Index(fields=['nome']),
            models.Index(fields=['categoria']),
        ]

    def __str__(self):
        """
        Representação string que prioriza código CID quando disponível.
        Formato: "CID - Nome" ou apenas "Nome"
        """
        if self.codigo_cid:
            return f"{self.codigo_cid} - {self.nome}"
        return self.nome


class Alergia(models.Model):
    """
    MODELO: ALERGIA MÉDICA
    
    Registra alergias com classificação detalhada por tipo e gravidade.
    Sistema estruturado para suporte a protocolos médicos específicos.
    
    Campos principais:
    - nome: Denominação da alergia
    - tipo: Classificação por categoria (choices)
    - gravidade: Nível de severidade (choices)
    - observacoes: Detalhes clínicos adicionais
    """
    
    # Constantes para choices fields - facilita manutenção e consistência
    TIPOS_ALERGIA = [
        ("alimentar", "Alimentar"),
        ("medicamentosa", "Medicamentosa"),
        ("respiratoria", "Respiratória"),
        ("cutanea", "Cutânea"),
        ("contato", "Contato"),
        ("outra", "Outra"),
    ]

    GRAVIDADES = [
        ("leve", "Leve"),
        ("moderada", "Moderada"),
        ("severa", "Severa"),
        ("muito_severa", "Muito Severa"),
    ]

    nome = models.CharField(
        max_length=200, 
        help_text="Nome da alergia"
    )
    tipo = models.CharField(
        max_length=20, 
        choices=TIPOS_ALERGIA, 
        blank=True
    )
    gravidade = models.CharField(
        max_length=20, 
        choices=GRAVIDADES, 
        blank=True
    )
    observacoes = models.TextField(
        blank=True, 
        help_text="Observações adicionais"
    )
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Alergia"
        verbose_name_plural = "Alergias"
        # Índices para filtros por tipo e gravidade
        indexes = [
            models.Index(fields=['tipo']),
            models.Index(fields=['gravidade']),
            models.Index(fields=['nome']),
        ]

    def __str__(self):
        return self.nome


class Doenca(models.Model):
    """
    MODELO: DOENÇA PRÉVIA
    
    Cataloga doenças para histórico médico de pacientes.
    Diferencia doenças crônicas para acompanhamento especializado.
    
    Campos principais:
    - codigo_cid: Código CID-10 quando aplicável
    - nome: Denominação da doença
    - categoria: Agrupamento por especialidade
    - eh_cronica: Flag para doenças crônicas (importante para acompanhamento)
    - descricao: Detalhes clínicos relevantes
    """
    codigo_cid = models.CharField(
        max_length=10, 
        blank=True, 
        help_text="Código CID-10"
    )
    nome = models.CharField(
        max_length=300, 
        help_text="Nome da doença"
    )
    categoria = models.CharField(
        max_length=100, 
        blank=True, 
        help_text="Categoria da doença"
    )
    eh_cronica = models.BooleanField(
        default=False, 
        help_text="É uma doença crônica?"
    )
    descricao = models.TextField(
        blank=True, 
        help_text="Descrição detalhada"
    )
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Doença"
        verbose_name_plural = "Doenças"
        # Índices para performance em buscas e filtros
        indexes = [
            models.Index(fields=['codigo_cid']),
            models.Index(fields=['nome']),
            models.Index(fields=['categoria']),
            models.Index(fields=['eh_cronica']),  # Para filtrar doenças crônicas
        ]

    def __str__(self):
        """
        Representação string que prioriza código CID quando disponível.
        Similar ao modelo Diagnostico para consistência.
        """
        if self.codigo_cid:
            return f"{self.codigo_cid} - {self.nome}"
        return self.nome
