# ==============================================================================
# VIEWS DO SISTEMA DE HISTÓRICO MÉDICO
# ==============================================================================
# Este módulo gerencia o sistema completo de históricos médicos, incluindo:
# - Listagem de históricos (geral e por paciente)
# - Criação de novos históricos com múltiplos medicamentos/doenças/alergias
# - Edição de históricos existentes
# - Processamento dinâmico de relacionamentos múltiplos
#
# Funcionalidades avançadas:
# - Sistema de múltiplos medicamentos por consulta
# - Processamento dinâmico de campos via JavaScript
# - Validação de dados dos cadastros auxiliares
# - Interface unificada para criação e edição
# ==============================================================================

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

# Importa modelos dos cadastros auxiliares para datalists
from cadastros.models import Alergia, Diagnostico, Doenca, Medicamento, TipoConsulta
from pacientes.models import Paciente

# Importa modelos e forms locais
from .forms import HistoricoForm
from .models import AlergiaRegistrada, DoencaPrevia, Historico, MedicamentoPrescrito


@login_required
def lista_historicos_geral(request):
    """
    LISTAGEM GERAL DE HISTÓRICOS

    Exibe todos os históricos do sistema em ordem cronológica decrescente.
    Útil para visualização geral da atividade clínica.

    Otimizações implementadas:
    - select_related para evitar N+1 queries
    - ordenação por data_consulta e criado_em

    Args:
        request: HttpRequest object

    Returns:
        HttpResponse: Lista completa de históricos do sistema
    """
    historicos = (
        Historico.objects.all()
        .order_by("-data_consulta", "-criado_em")  # Mais recentes primeiro
        .select_related("paciente")  # Otimização: carrega paciente em uma query
    )
    return render(
        request,
        "historico/lista_historicos_geral.html",
        {"historicos": historicos},
    )


@login_required
def lista_historicos(request, paciente_id):
    """
    LISTAGEM DE HISTÓRICO POR PACIENTE

    Exibe histórico médico completo de um paciente específico.
    Entrada principal para visualização do prontuário individual.

    Args:
        request: HttpRequest object
        paciente_id: ID do paciente para filtrar históricos

    Returns:
        HttpResponse: Lista de históricos do paciente específico
    """
    paciente = get_object_or_404(Paciente, pk=paciente_id)
    historicos = Historico.objects.filter(paciente=paciente).order_by(
        "-data_consulta", "-criado_em"
    )

    # Carrega tipos de consulta com cores para o template
    tipos_consulta = TipoConsulta.objects.filter(ativo=True).values("nome", "cor")
    tipos_consulta_dict = {tipo["nome"]: tipo["cor"] for tipo in tipos_consulta}

    return render(
        request,
        "historico/lista_historicos.html",
        {
            "paciente": paciente,
            "historicos": historicos,
            "tipos_consulta_cores": tipos_consulta_dict,
        },
    )


@login_required
def novo_historico(request, paciente_id):
    """
    CRIAÇÃO DE NOVO HISTÓRICO MÉDICO

    Interface complexa para registro de consulta médica completa incluindo:
    - Dados básicos (data, tipo, descrição, diagnóstico)
    - Múltiplos medicamentos com dosagem, frequência e duração
    - Múltiplas doenças prévias
    - Múltiplas alergias registradas

    Lógica de processamento:
    1. Carrega dados dos cadastros auxiliares para autocomplete
    2. No POST, processa campos dinâmicos usando prefixos identificadores
    3. Cria registro principal do histórico
    4. Processa e cria relacionamentos múltiplos (medicamentos, doenças, alergias)

    Args:
        request: HttpRequest object
        paciente_id: ID do paciente para o novo histórico

    Returns:
        HttpResponse: Formulário de criação ou redirect após sucesso
    """
    paciente = get_object_or_404(Paciente, pk=paciente_id)

    # Carrega dados dos cadastros para os datalists (autocomplete)
    tipos_consulta = TipoConsulta.objects.all()
    diagnosticos = Diagnostico.objects.all()
    medicamentos = Medicamento.objects.all()
    doencas = Doenca.objects.all()
    alergias = Alergia.objects.all()

    if request.method == "POST":
        form = HistoricoForm(request.POST)
        if form.is_valid():
            # Cria histórico principal sem salvar ainda
            historico = form.save(commit=False)
            historico.paciente = paciente
            historico.usuario = request.user
            historico.save()

            # PROCESSAMENTO DE MÚLTIPLOS MEDICAMENTOS
            # Busca todos os campos que começam com "medicamento_"
            medicamento_keys = [
                key for key in request.POST.keys() if key.startswith("medicamento_")
            ]

            for key in medicamento_keys:
                # Extrai o ID único do medicamento (ex: "medicamento_1" -> "1")
                medicamento_id = key.split("_")[1]
                medicamento_nome = request.POST.get(f"medicamento_{medicamento_id}")

                # Só cria registro se o nome do medicamento foi preenchido
                if medicamento_nome:
                    MedicamentoPrescrito.objects.create(
                        historico=historico,
                        medicamento=medicamento_nome,
                        dosagem=request.POST.get(f"dosagem_{medicamento_id}", ""),
                        frequencia=request.POST.get(f"frequencia_{medicamento_id}", ""),
                        duracao=request.POST.get(f"duracao_{medicamento_id}", ""),
                        observacoes=request.POST.get(
                            f"observacoes_{medicamento_id}", ""
                        ),
                    )

            # PROCESSAMENTO DE MÚLTIPLAS DOENÇAS PRÉVIAS
            doenca_keys = [
                key for key in request.POST.keys() if key.startswith("doenca_")
            ]

            for key in doenca_keys:
                doenca_id = key.split("_")[1]
                doenca_nome = request.POST.get(f"doenca_{doenca_id}")

                if doenca_nome:
                    DoencaPrevia.objects.create(
                        historico=historico,
                        nome=doenca_nome,
                    )

            # PROCESSAMENTO DE MÚLTIPLAS ALERGIAS
            alergia_keys = [
                key for key in request.POST.keys() if key.startswith("alergia_")
            ]

            for key in alergia_keys:
                alergia_id = key.split("_")[1]
                alergia_nome = request.POST.get(f"alergia_{alergia_id}")

                if alergia_nome:
                    AlergiaRegistrada.objects.create(
                        historico=historico,
                        nome=alergia_nome,
                    )

            # Redireciona para lista de históricos do paciente
            return redirect("lista_historicos", paciente_id=paciente.id)
    else:
        # Inicializa formulário
        # ! o aviso do console de que o formato colocado no value do input da data estava errado veio daqui
        form = HistoricoForm()

    # Contexto completo para o template
    context = {
        "form": form,
        "paciente": paciente,
        "tipos_consulta": tipos_consulta,
        "diagnosticos": diagnosticos,
        "medicamentos": medicamentos,
        "doencas": doencas,
        "alergias": alergias,
    }

    return render(request, "historico/novo_historico.html", context)


@login_required
def detalhar_historico(request, historico_id):
    """
    DETALHAMENTO COMPLETO DE HISTÓRICO MÉDICO

    Exibe todos os detalhes de um histórico específico incluindo:
    - Dados básicos da consulta (data, tipo, descrição, diagnóstico)
    - Lista completa de medicamentos prescritos com dosagens
    - Doenças prévias registradas
    - Alergias identificadas
    - Tratamentos anteriores e observações
    - Metadados (data criação, atualização, usuário responsável)

    Esta view carrega relacionamentos via select_related/prefetch_related
    para otimizar as queries e apresentar interface detalhada similar
    ao detalhar_paciente.

    Args:
        request: HttpRequest object
        historico_id: ID do histórico a ser detalhado

    Returns:
        HttpResponse: Página com detalhes completos do histórico médico
    """
    historico = get_object_or_404(
        Historico.objects.select_related("paciente", "usuario").prefetch_related(
            "medicamentos_prescritos", "doencas_previas", "alergias_registradas"
        ),
        pk=historico_id,
    )

    # Carrega tipos de consulta com cores para o template
    tipos_consulta = TipoConsulta.objects.filter(ativo=True).values("nome", "cor")
    tipos_consulta_dict = {tipo["nome"]: tipo["cor"] for tipo in tipos_consulta}

    context = {
        "historico": historico,
        "paciente": historico.paciente,
        "tipos_consulta_cores": tipos_consulta_dict,
    }

    return render(request, "historico/detalhar_historico.html", context)


@login_required
def editar_historico(request, historico_id):
    """
    EDIÇÃO DE HISTÓRICO MÉDICO EXISTENTE

    Interface idêntica à criação, mas com pré-carregamento de dados existentes.
    Estratégia de atualização: removes todos os relacionamentos e recria com novos dados.
    Esta abordagem garante consistência e simplicidade no processamento.

    Lógica de edição:
    1. Carrega histórico existente e dados relacionados
    2. Carrega dados dos cadastros para autocomplete
    3. No POST, remove relacionamentos existentes
    4. Recria todos os relacionamentos com novos dados
    5. Mantém a mesma lógica de processamento do novo_historico

    Args:
        request: HttpRequest object
        historico_id: ID do histórico a ser editado

    Returns:
        HttpResponse: Formulário de edição ou redirect após sucesso
    """
    historico = get_object_or_404(Historico, pk=historico_id)
    paciente = historico.paciente

    # Carrega dados dos cadastros para os datalists
    tipos_consulta = TipoConsulta.objects.all()
    diagnosticos = Diagnostico.objects.all()
    medicamentos = Medicamento.objects.all()
    doencas = Doenca.objects.all()
    alergias = Alergia.objects.all()

    # Carrega dados existentes para pré-preenchimento no template
    medicamentos_prescritos = historico.medicamentos_prescritos.all()
    doencas_previas = historico.doencas_previas.all()
    alergias_registradas = historico.alergias_registradas.all()

    if request.method == "POST":
        # Form ligado à instância existente para update
        form = HistoricoForm(request.POST, instance=historico)
        if form.is_valid():
            historico = form.save()

            # ESTRATÉGIA DE ATUALIZAÇÃO: Delete e Recria
            # Remove todos os relacionamentos existentes
            historico.medicamentos_prescritos.all().delete()
            historico.doencas_previas.all().delete()
            historico.alergias_registradas.all().delete()

            # REPROCESSA MEDICAMENTOS (lógica idêntica ao novo_historico)
            medicamento_keys = [
                key for key in request.POST.keys() if key.startswith("medicamento_")
            ]

            for key in medicamento_keys:
                medicamento_id = key.split("_")[1]
                medicamento_nome = request.POST.get(f"medicamento_{medicamento_id}")

                if medicamento_nome:
                    MedicamentoPrescrito.objects.create(
                        historico=historico,
                        medicamento=medicamento_nome,
                        dosagem=request.POST.get(f"dosagem_{medicamento_id}", ""),
                        frequencia=request.POST.get(f"frequencia_{medicamento_id}", ""),
                        duracao=request.POST.get(f"duracao_{medicamento_id}", ""),
                        observacoes=request.POST.get(
                            f"observacoes_{medicamento_id}", ""
                        ),
                    )

            # REPROCESSA DOENÇAS PRÉVIAS
            doenca_keys = [
                key for key in request.POST.keys() if key.startswith("doenca_")
            ]

            for key in doenca_keys:
                doenca_id = key.split("_")[1]
                doenca_nome = request.POST.get(f"doenca_{doenca_id}")

                if doenca_nome:
                    DoencaPrevia.objects.create(
                        historico=historico,
                        nome=doenca_nome,
                    )

            # REPROCESSA ALERGIAS
            alergia_keys = [
                key for key in request.POST.keys() if key.startswith("alergia_")
            ]

            for key in alergia_keys:
                alergia_id = key.split("_")[1]
                alergia_nome = request.POST.get(f"alergia_{alergia_id}")

                if alergia_nome:
                    AlergiaRegistrada.objects.create(
                        historico=historico,
                        nome=alergia_nome,
                    )

            return redirect("lista_historicos", paciente_id=paciente.id)
    else:
        # Carrega formulário com dados atuais do histórico
        form = HistoricoForm(instance=historico)

    # Contexto completo incluindo dados existentes para pré-preenchimento
    context = {
        "form": form,
        "paciente": paciente,
        "historico": historico,
        "tipos_consulta": tipos_consulta,
        "diagnosticos": diagnosticos,
        "medicamentos": medicamentos,
        "doencas": doencas,
        "alergias": alergias,
        # Dados existentes para o JavaScript pré-carregar nos campos dinâmicos
        "medicamentos_prescritos": medicamentos_prescritos,
        "doencas_previas": doencas_previas,
        "alergias_registradas": alergias_registradas,
        # Flag para o template identificar que está em modo edição
        "editando": True,
    }

    return render(request, "historico/editar_historico.html", context)


@login_required
def deletar_historico(request, historico_id):
    """
    DELEÇÃO DE HISTÓRICO MÉDICO

    Permite a remoção de um histórico médico específico.
    Implementa confirmação para evitar deleções acidentais.

    Fluxo:
    1. GET: Exibe página de confirmação
    2. POST: Realiza a deleção e redireciona para lista de históricos do paciente

    Args:
        request: HttpRequest object
        historico_id: ID do histórico a ser deletado

    Returns:
        HttpResponse: Página de confirmação ou redirect após deleção
    """
    historico = get_object_or_404(Historico, pk=historico_id)
    paciente_id = historico.paciente.id

    if request.method == "POST":
        # Deleta o histórico e redireciona
        historico.delete()
        return redirect("lista_historicos", paciente_id=paciente_id)

    return render(request, "historico/confirmar_delecao.html", {"historico": historico})


@login_required
def api_deletar_historico(request, historico_id):
    """
    API PARA DELEÇÃO VIA AJAX DE HISTÓRICO MÉDICO

    Endpoint para deletar histórico via requisição AJAX.
    Usado pelos botões de delete dinâmicos no JavaScript.

    Args:
        request: HttpRequest object
        historico_id: ID do histórico a ser deletado

    Returns:
        JsonResponse: Confirmação de sucesso ou erro
    """
    try:
        historico = get_object_or_404(Historico, pk=historico_id)
        historico.delete()
        return JsonResponse({"success": True})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})
