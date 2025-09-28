# ==============================================================================
# CADASTROS - VIEWS DO SISTEMA DE GESTÃO CLÍNICA
# ==============================================================================
# Este módulo contém todas as views para gerenciamento dos cadastros auxiliares
# do sistema clínico (medicamentos, tipos de consulta, diagnósticos, etc.)
#
# Funcionalidades implementadas:
# - CRUD completo para todas as entidades
# - Sistema de busca para listas grandes
# - Pré-preenchimento de formulários via GET parameters
# - API JSON para atualização dinâmica de dados
# - Proteção de rotas com @login_required
# ==============================================================================

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

# Importação dos formulários customizados com validações
from .forms import (
    AlergiaForm,
    DiagnosticoForm,
    DoencaForm,
    MedicamentoForm,
    TipoConsultaForm,
)

# Importação dos modelos de dados
from .models import Alergia, Diagnostico, Doenca, Medicamento, TipoConsulta


@login_required
def index_cadastros(request):
    """
    VIEW PRINCIPAL DO MÓDULO CADASTROS

    Exibe o dashboard principal com estatísticas de todos os cadastros.
    Mostra contadores de registros ativos para cada entidade.

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Renderiza template de índice com contexto estatístico
    """
    # Calcula estatísticas de cada entidade (apenas registros ativos)
    context = {
        "total_medicamentos": Medicamento.objects.filter(ativo=True).count(),
        "total_tipos_consulta": TipoConsulta.objects.filter(ativo=True).count(),
        "total_diagnosticos": Diagnostico.objects.filter(ativo=True).count(),
        "total_alergias": Alergia.objects.filter(ativo=True).count(),
        "total_doencas": Doenca.objects.filter(ativo=True).count(),
    }
    return render(request, "cadastros/index.html", context)


# ==============================================================================
# SEÇÃO: GERENCIAMENTO DE MEDICAMENTOS
# ==============================================================================
# Implementa CRUD completo para medicamentos com funcionalidades:
# - Listagem com busca por nome
# - Criação com pré-preenchimento opcional
# - Edição de registros existentes
# - Soft delete (campo 'ativo')
# ==============================================================================


@login_required
def listar_medicamentos(request):
    """
    LISTA MEDICAMENTOS COM BUSCA

    Exibe todos os medicamentos ativos com funcionalidade de busca.
    Permite filtrar por nome usando query parameter 'q'.

    Args:
        request: HttpRequest object com possível parâmetro 'q' para busca

    Returns:
        HttpResponse: Lista de medicamentos filtrada ou completa
    """
    # Busca apenas medicamentos ativos
    medicamentos = Medicamento.objects.filter(ativo=True)

    # Implementa busca case-insensitive por nome
    q = request.GET.get("q", "").strip()
    if q:
        medicamentos = medicamentos.filter(nome__icontains=q)

    return render(
        request,
        "cadastros/medicamentos/listar.html",
        {"medicamentos": medicamentos, "q": q},
    )


@login_required
def criar_medicamento(request):
    """
    CRIAÇÃO DE NOVO MEDICAMENTO

    Permite criar medicamento com pré-preenchimento opcional via GET parameter.
    Útil quando chamado via popup ou link direto com nome sugerido.

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Formulário de criação ou redirect após sucesso
    """
    # Pré-preenchimento via GET parameter (usado em popups)
    nome_inicial = request.GET.get("nome", "")

    if request.method == "POST":
        form = MedicamentoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Medicamento cadastrado com sucesso!")
            return redirect("listar_medicamentos")
    else:
        # Inicializa formulário com dados pré-preenchidos se fornecidos
        initial_data = {}
        if nome_inicial:
            initial_data["nome"] = nome_inicial
        form = MedicamentoForm(initial=initial_data)

    return render(
        request,
        "cadastros/medicamentos/form.html",
        {"form": form, "title": "Novo Medicamento"},
    )


@login_required
def editar_medicamento(request, pk):
    """
    EDIÇÃO DE MEDICAMENTO EXISTENTE

    Permite modificar dados de medicamento já cadastrado.
    Usa get_object_or_404 para tratamento seguro de IDs inválidos.

    Args:
        request: HttpRequest object
        pk: Primary key do medicamento a ser editado

    Returns:
        HttpResponse: Formulário de edição ou redirect após sucesso
    """
    medicamento = get_object_or_404(Medicamento, pk=pk)

    if request.method == "POST":
        # Formulário ligado à instância existente para update
        form = MedicamentoForm(request.POST, instance=medicamento)
        if form.is_valid():
            form.save()
            messages.success(request, "Medicamento atualizado com sucesso!")
            return redirect("listar_medicamentos")
    else:
        # Carrega formulário com dados atuais
        form = MedicamentoForm(instance=medicamento)

    return render(
        request,
        "cadastros/medicamentos/form.html",
        {"form": form, "title": "Editar Medicamento", "medicamento": medicamento},
    )


@login_required
def deletar_medicamento(request, id):
    medicamento = get_object_or_404(Medicamento, id=id)
    if request.method == "POST":
        nome = medicamento.nome
        medicamento.delete()
        messages.success(request, f'Medicamento "{nome}" foi excluído com sucesso.')
        return redirect("listar_medicamentos")
    return redirect("listar_medicamentos")


# ==============================================================================
# SEÇÃO: GERENCIAMENTO DE TIPOS DE CONSULTA
# ==============================================================================
# Funcionalidades similares aos medicamentos, mas sem busca (lista menor)
# ==============================================================================


@login_required
def listar_tipos_consulta(request):
    """
    LISTA TIPOS DE CONSULTA

    Exibe todos os tipos de consulta ativos.
    Não implementa busca por ser tipicamente uma lista pequena.

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Lista completa de tipos de consulta
    """
    tipos = TipoConsulta.objects.filter(ativo=True)
    return render(request, "cadastros/tipos_consulta/listar.html", {"tipos": tipos})


@login_required
def criar_tipo_consulta(request):
    """
    CRIAÇÃO DE NOVO TIPO DE CONSULTA

    Similar ao criar_medicamento, com pré-preenchimento opcional.

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Formulário de criação ou redirect após sucesso
    """
    nome_inicial = request.GET.get("nome", "")

    if request.method == "POST":
        form = TipoConsultaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Tipo de consulta cadastrado com sucesso!")
            return redirect("listar_tipos_consulta")
    else:
        initial_data = {}
        if nome_inicial:
            initial_data["nome"] = nome_inicial
        form = TipoConsultaForm(initial=initial_data)

    return render(
        request,
        "cadastros/tipos_consulta/form.html",
        {"form": form, "title": "Novo Tipo de Consulta"},
    )


@login_required
def editar_tipo_consulta(request, pk):
    """
    EDIÇÃO DE TIPO DE CONSULTA EXISTENTE

    Args:
        request: HttpRequest object
        pk: Primary key do tipo de consulta

    Returns:
        HttpResponse: Formulário de edição ou redirect após sucesso
    """
    tipo = get_object_or_404(TipoConsulta, pk=pk)

    if request.method == "POST":
        form = TipoConsultaForm(request.POST, instance=tipo)
        if form.is_valid():
            form.save()
            messages.success(request, "Tipo de consulta atualizado com sucesso!")
            return redirect("listar_tipos_consulta")
    else:
        form = TipoConsultaForm(instance=tipo)

    return render(
        request,
        "cadastros/tipos_consulta/form.html",
        {"form": form, "title": "Editar Tipo de Consulta", "tipo": tipo},
    )


@login_required
def deletar_tipo_consulta(request, id):
    tipo_consulta = get_object_or_404(TipoConsulta, id=id)
    if request.method == "POST":
        nome = tipo_consulta.nome
        tipo_consulta.delete()
        messages.success(
            request, f'Tipo de consulta "{nome}" foi excluído com sucesso.'
        )
        return redirect("listar_tipos_consulta")
    return redirect("listar_tipos_consulta")


# ==============================================================================
# SEÇÃO: GERENCIAMENTO DE DIAGNÓSTICOS
# ==============================================================================
# Implementa busca por ser uma lista potencialmente grande
# ==============================================================================


@login_required
def listar_diagnosticos(request):
    """
    LISTA DIAGNÓSTICOS COM BUSCA

    Similar aos medicamentos, implementa busca case-insensitive.

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Lista de diagnósticos filtrada ou completa
    """
    diagnosticos = Diagnostico.objects.filter(ativo=True)
    q = request.GET.get("q", "").strip()
    if q:
        diagnosticos = diagnosticos.filter(nome__icontains=q)

    return render(
        request,
        "cadastros/diagnosticos/listar.html",
        {"diagnosticos": diagnosticos, "q": q},
    )


@login_required
def criar_diagnostico(request):
    """
    CRIAÇÃO DE NOVO DIAGNÓSTICO

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Formulário de criação ou redirect após sucesso
    """
    nome_inicial = request.GET.get("nome", "")

    if request.method == "POST":
        form = DiagnosticoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Diagnóstico cadastrado com sucesso!")
            return redirect("listar_diagnosticos")
    else:
        initial_data = {}
        if nome_inicial:
            initial_data["nome"] = nome_inicial
        form = DiagnosticoForm(initial=initial_data)

    return render(
        request,
        "cadastros/diagnosticos/form.html",
        {"form": form, "title": "Novo Diagnóstico"},
    )


@login_required
def editar_diagnostico(request, pk):
    """
    EDIÇÃO DE DIAGNÓSTICO EXISTENTE

    Args:
        request: HttpRequest object
        pk: Primary key do diagnóstico

    Returns:
        HttpResponse: Formulário de edição ou redirect após sucesso
    """
    diagnostico = get_object_or_404(Diagnostico, pk=pk)

    if request.method == "POST":
        form = DiagnosticoForm(request.POST, instance=diagnostico)
        if form.is_valid():
            form.save()
            messages.success(request, "Diagnóstico atualizado com sucesso!")
            return redirect("listar_diagnosticos")
    else:
        form = DiagnosticoForm(instance=diagnostico)

    return render(
        request,
        "cadastros/diagnosticos/form.html",
        {"form": form, "title": "Editar Diagnóstico", "diagnostico": diagnostico},
    )


@login_required
def deletar_diagnostico(request, id):
    diagnostico = get_object_or_404(Diagnostico, id=id)
    if request.method == "POST":
        nome = diagnostico.nome
        diagnostico.delete()
        messages.success(request, f'Diagnóstico "{nome}" foi excluído com sucesso.')
        return redirect("listar_diagnosticos")
    return redirect("listar_diagnosticos")


# ==============================================================================
# SEÇÃO: GERENCIAMENTO DE ALERGIAS
# ==============================================================================
# Sistema completo para cadastro de alergias médicas
# ==============================================================================


@login_required
def listar_alergias(request):
    """
    LISTA ALERGIAS COM BUSCA

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Lista de alergias filtrada ou completa
    """
    alergias = Alergia.objects.filter(ativo=True)
    q = request.GET.get("q", "").strip()
    if q:
        alergias = alergias.filter(nome__icontains=q)

    return render(
        request, "cadastros/alergias/listar.html", {"alergias": alergias, "q": q}
    )


@login_required
def criar_alergia(request):
    """
    CRIAÇÃO DE NOVA ALERGIA

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Formulário de criação ou redirect após sucesso
    """
    nome_inicial = request.GET.get("nome", "")

    if request.method == "POST":
        form = AlergiaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Alergia cadastrada com sucesso!")
            return redirect("listar_alergias")
    else:
        initial_data = {}
        if nome_inicial:
            initial_data["nome"] = nome_inicial
        form = AlergiaForm(initial=initial_data)

    return render(
        request, "cadastros/alergias/form.html", {"form": form, "title": "Nova Alergia"}
    )


@login_required
def editar_alergia(request, pk):
    """
    EDIÇÃO DE ALERGIA EXISTENTE

    Args:
        request: HttpRequest object
        pk: Primary key da alergia

    Returns:
        HttpResponse: Formulário de edição ou redirect após sucesso
    """
    alergia = get_object_or_404(Alergia, pk=pk)

    if request.method == "POST":
        form = AlergiaForm(request.POST, instance=alergia)
        if form.is_valid():
            form.save()
            messages.success(request, "Alergia atualizada com sucesso!")
            return redirect("listar_alergias")
    else:
        form = AlergiaForm(instance=alergia)

    return render(
        request,
        "cadastros/alergias/form.html",
        {"form": form, "title": "Editar Alergia", "alergia": alergia},
    )


@login_required
def deletar_alergia(request, id):
    alergia = get_object_or_404(Alergia, id=id)
    if request.method == "POST":
        nome = alergia.nome
        alergia.delete()
        messages.success(request, f'Alergia "{nome}" foi excluída com sucesso.')
        return redirect("listar_alergias")
    return redirect("listar_alergias")


# ==============================================================================
# SEÇÃO: GERENCIAMENTO DE DOENÇAS
# ==============================================================================
# Sistema de cadastro de doenças prévias para histórico médico
# ==============================================================================


@login_required
def listar_doencas(request):
    """
    LISTA DOENÇAS COM BUSCA

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Lista de doenças filtrada ou completa
    """
    doencas = Doenca.objects.filter(ativo=True)
    q = request.GET.get("q", "").strip()
    if q:
        doencas = doencas.filter(nome__icontains=q)

    return render(
        request, "cadastros/doencas/listar.html", {"doencas": doencas, "q": q}
    )


@login_required
def criar_doenca(request):
    """
    CRIAÇÃO DE NOVA DOENÇA

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Formulário de criação ou redirect após sucesso
    """
    nome_inicial = request.GET.get("nome", "")

    if request.method == "POST":
        form = DoencaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Doença cadastrada com sucesso!")
            return redirect("listar_doencas")
    else:
        initial_data = {}
        if nome_inicial:
            initial_data["nome"] = nome_inicial
        form = DoencaForm(initial=initial_data)

    return render(
        request, "cadastros/doencas/form.html", {"form": form, "title": "Nova Doença"}
    )


@login_required
def editar_doenca(request, pk):
    """
    EDIÇÃO DE DOENÇA EXISTENTE

    Args:
        request: HttpRequest object
        pk: Primary key da doença

    Returns:
        HttpResponse: Formulário de edição ou redirect após sucesso
    """
    doenca = get_object_or_404(Doenca, pk=pk)

    if request.method == "POST":
        form = DoencaForm(request.POST, instance=doenca)
        if form.is_valid():
            form.save()
            messages.success(request, "Doença atualizada com sucesso!")
            return redirect("listar_doencas")
    else:
        form = DoencaForm(instance=doenca)

    return render(
        request,
        "cadastros/doencas/form.html",
        {"form": form, "title": "Editar Doença", "doenca": doenca},
    )


@login_required
def deletar_doenca(request, id):
    doenca = get_object_or_404(Doenca, id=id)
    if request.method == "POST":
        nome = doenca.nome
        doenca.delete()
        messages.success(request, f'Doença "{nome}" foi excluída com sucesso.')
        return redirect("listar_doencas")
    return redirect("listar_doencas")


# ==============================================================================
# SEÇÃO: API PARA ATUALIZAÇÃO DINÂMICA DE DADOS
# ==============================================================================
# Esta API permite que o frontend obtenha dados atualizados dos cadastros
# sem recarregar a página completa. Usado pelos botões de refresh nos formulários.
# ==============================================================================


@login_required
def api_cadastros(request):
    """
    API JSON PARA DADOS DOS CADASTROS

    Retorna todos os cadastros ativos em formato JSON para uso via AJAX.
    Usado pelos botões de refresh nos formulários de histórico médico.

    Segurança:
    - Verifica se é requisição AJAX via header X-Requested-With
    - Protegido com @login_required

    Args:
        request: HttpRequest object (deve ser AJAX)

    Returns:
        JsonResponse: Dados de todos os cadastros ou erro 403
    """
    # Verifica se é requisição AJAX válida
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        # Compila dados de todas as entidades ativas
        data = {
            "tipos_consulta": [
                tc.nome for tc in TipoConsulta.objects.filter(ativo=True)
            ],
            "diagnosticos": [d.nome for d in Diagnostico.objects.filter(ativo=True)],
            "medicamentos": [m.nome for m in Medicamento.objects.filter(ativo=True)],
            "doencas": [d.nome for d in Doenca.objects.filter(ativo=True)],
            "alergias": [a.nome for a in Alergia.objects.filter(ativo=True)],
        }
        return JsonResponse(data)
    else:
        # Rejeita requisições não-AJAX por segurança
        return JsonResponse({"error": "Unauthorized"}, status=403)
