# ==============================================================================
# VIEWS DO SISTEMA DE PACIENTES
# ==============================================================================
# Este módulo implementa todas as operações CRUD para o modelo Paciente.
#
# Funcionalidades implementadas:
# - CRUD completo (Create, Read, Update, Delete)
# - Sistema de busca por nome ou email
# - Proteção de rotas com @login_required
# - Tratamento seguro de objetos com get_object_or_404
# - Redirecionamentos inteligentes pós-operação
# ==============================================================================

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from pacientes.forms import PacienteForm
from pacientes.models import Paciente


@login_required
def listar_pacientes(request):
    """
    LISTAGEM DE PACIENTES COM BUSCA

    Exibe todos os pacientes com funcionalidade de busca integrada.
    Busca simultânea em nome e email para máxima flexibilidade.

    Funcionalidades:
    - Busca case-insensitive em nome e email
    - Ordenação alfabética por nome
    - Suporte a query parameters para bookmarking de buscas

    Args:
        request: HttpRequest object com possível parâmetro 'q' para busca

    Returns:
        HttpResponse: Lista de pacientes filtrada ou completa
    """
    # Inicia com todos os pacientes
    pacientes = Paciente.objects.all()

    # Implementa busca por nome ou email usando Q objects
    query = request.GET.get("q")
    if query:
        from django.db.models import Q

        # Busca case-insensitive em nome e email simultaneamente
        pacientes = pacientes.filter(
            Q(nome__icontains=query) | Q(email__icontains=query)
        )

    # Ordenação alfabética por nome para consistência
    pacientes = pacientes.order_by("nome")

    return render(
        request, "pacientes/listar.html", {"pacientes": pacientes, "query": query}
    )


@login_required
def detalhar_paciente(request, pk):
    """
    VISUALIZAÇÃO DETALHADA DO PACIENTE

    Exibe informações completas de um paciente específico.
    Ponto de entrada para outras operações (editar, históricos).

    Args:
        request: HttpRequest object
        pk: Primary key do paciente

    Returns:
        HttpResponse: Página de detalhes do paciente
    """
    # Busca segura com tratamento de 404
    paciente = get_object_or_404(Paciente, id=pk)
    return render(request, "pacientes/detalhar.html", {"paciente": paciente})


@login_required
def novo_paciente(request):
    """
    CRIAÇÃO DE NOVO PACIENTE

    Interface para cadastro de novos pacientes com validação completa.
    Inclui validações customizadas de CPF e tratamento de erros.

    Fluxo:
    1. GET: Exibe formulário vazio
    2. POST válido: Salva paciente e redireciona para listagem
    3. POST inválido: Reexibe formulário com erros

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Formulário de criação ou redirect após sucesso
    """
    if request.method == "POST":
        form = PacienteForm(request.POST)
        if form.is_valid():
            # Salva novo paciente (formatações automáticas aplicadas no model)
            form.save()
            return redirect("listar_pacientes")
    else:
        # Formulário vazio para GET
        form = PacienteForm()

    return render(request, "pacientes/novo.html", {"form": form})


@login_required
def editar_paciente(request, pk):
    """
    EDIÇÃO DE PACIENTE EXISTENTE

    Interface para modificação de dados de paciente já cadastrado.
    Preserva dados não alterados e aplica validações.

    Fluxo:
    1. GET: Carrega formulário com dados atuais
    2. POST válido: Atualiza dados e redireciona para detalhes
    3. POST inválido: Reexibe formulário com erros

    Args:
        request: HttpRequest object
        pk: Primary key do paciente a ser editado

    Returns:
        HttpResponse: Formulário de edição ou redirect após sucesso
    """
    # Busca segura do paciente
    paciente = get_object_or_404(Paciente, id=pk)

    if request.method == "POST":
        # Formulário ligado à instância existente
        form = PacienteForm(request.POST, instance=paciente)
        if form.is_valid():
            form.save()
            # Redireciona para detalhes após edição bem-sucedida
            return redirect("detalhar_paciente", pk=paciente.pk)
    else:
        # Carrega formulário com dados atuais
        form = PacienteForm(instance=paciente)

    return render(
        request, "pacientes/editar.html", {"form": form, "paciente": paciente}
    )


@login_required
def deletar_paciente(request, pk):
    """
    EXCLUSÃO DE PACIENTE

    Interface para remoção segura de pacientes do sistema.
    Implementa confirmação antes da exclusão para evitar acidentes.

    Importante: Esta operação pode falhar se o paciente tiver históricos
    médicos associados devido ao PROTECT constraint no modelo Historico.

    Fluxo:
    1. GET: Exibe página de confirmação
    2. POST: Executa exclusão e redireciona para listagem

    Args:
        request: HttpRequest object
        pk: Primary key do paciente a ser deletado

    Returns:
        HttpResponse: Página de confirmação ou redirect após exclusão
    """
    # Busca segura do paciente
    paciente = get_object_or_404(Paciente, id=pk)
    historicos_paciente = paciente.historicos.count()

    if request.method == "POST":
        # Executa exclusão após confirmação
        # Primeiro exclui todos os históricos do paciente para evitar PROTECT constraint
        paciente.historicos.all().delete()
        # Depois exclui o paciente
        paciente.delete()
        return redirect("listar_pacientes")

    # Exibe página de confirmação
    return render(
        request,
        "pacientes/deletar.html",
        {"paciente": paciente, "historicos_paciente": historicos_paciente},
    )
