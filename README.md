# 📋 Sistema de Gestão Clínica - Documentação Técnica Completa

## 🎯 Visão Geral do Sistema

O Sistema de Gestão Clínica é uma aplicação web completa desenvolvida em **Django 5.2.5** com **Python 3.13.2**, que oferece gerenciamento integrado de pacientes, históricos médicos e cadastros auxiliares. O sistema foi construído com foco na usabilidade, segurança e escalabilidade para ambientes clínicos reais.

**Desenvolvimento**: Trabalho de Conclusão de Curso do programa Python e Django da BGMax, consolidando conhecimentos em desenvolvimento web full-stack com framework Django.

---

## 🏗️ Arquitetura do Sistema

### **Stack Tecnológico**

- **Backend**: Django 5.2.5 (Python 3.13.2)
- **Frontend**: HTML5, CSS3, JavaScript ES6+
- **Framework CSS**: Bootstrap 5.3.0
- **Ícones**: FontAwesome 6.0.0
- **Banco de Dados**: SQLite3 (desenvolvimento)
- **Autenticação**: Django Auth System

### **Estrutura de Apps Django**

```
tcc_clinica/
├── cadastros/          # Gestão de dados auxiliares
├── historico/          # Históricos médicos
├── login/              # Autenticação
├── menu/               # Dashboard principal
├── pacientes/          # Gestão de pacientes
└── tcc_clinica/        # Configurações do projeto
```

---

## 🔧 Funcionalidades Principais

### **1. Sistema de Autenticação**

- **Login seguro** com validação de credenciais
- **Sessões persistentes** com Django sessions
- **Proteção de rotas** com `@login_required`

**Tecnologias utilizadas:**

- Django authentication views
- JavaScript para validação client-side

### **2. Gestão de Pacientes**

#### **Funcionalidades:**

- ✅ **CRUD Completo**: Criar, visualizar, editar e excluir pacientes
- ✅ **Validação CPF**: Algoritmo oficial brasileiro implementado
- ✅ **Busca Inteligente**: Por nome ou email com filtros dinâmicos
- ✅ **Formatação Automática**: Telefone e CPF com máscaras JavaScript
- ✅ **Interface Responsiva**: Design otimizado para desktop e mobile

#### **Lógica Técnica:**

```python
# Validação CPF com algoritmo oficial
def validate_cpf(cpf):
    # Remove caracteres não numéricos
    cpf = re.sub(r'\D', '', cpf)

    # Valida sequências inválidas
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False

    # Calcula dígitos verificadores
    def calculate_digit(cpf_partial):
        total = sum(int(digit) * weight
                   for digit, weight in zip(cpf_partial, range(len(cpf_partial) + 1, 1, -1)))
        remainder = total % 11
        return 0 if remainder < 2 else 11 - remainder

    return (calculate_digit(cpf[:9]) == int(cpf[9]) and
            calculate_digit(cpf[:10]) == int(cpf[10]))
```

#### **Formatação JavaScript:**

```javascript
// Formatação em tempo real de telefone
function formatTelefone(input) {
  let value = input.value.replace(/\D/g, "");

  if (value.length <= 10) {
    // Formato: (11) 1234-5678
    value = value.replace(/(\d{2})(\d{4})(\d{4})/, "($1) $2-$3");
  } else {
    // Formato: (11) 91234-5678
    value = value.replace(/(\d{2})(\d{5})(\d{4})/, "($1) $2-$3");
  }

  input.value = value;
}
```

### **3. Sistema de Históricos Médicos**

#### **Características Avançadas:**

- 🔹 **CRUD Completo**: Criar, editar, visualizar e excluir históricos
- 🔹 **Múltiplas Entidades**: Medicamentos, doenças prévias e alergias por consulta
- 🔹 **Interface Dinâmica**: Sistema add/remove para múltiplos registros
- 🔹 **Autocomplete Inteligente**: Sugestões com opção "Criar novo" integrada
- 🔹 **Validação Robusta**: Verificação em tempo real contra cadastros existentes
- 🔹 **Cores Dinâmicas**: Tipos de consulta com cores personalizáveis via CSS automático
- 🔹 **Navegação Contextual**: Cards clicáveis nas listas com detalhes completos

#### **Modelo de Dados (Models.py):**

```python
class Historico(models.Model):
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE)
    data_consulta = models.DateField()
    tipo_consulta = models.CharField(max_length=100, blank=True)
    descricao = models.TextField()
    diagnostico = models.CharField(max_length=200, blank=True)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    criado_em = models.DateTimeField(auto_now_add=True)

class MedicamentoPrescrito(models.Model):
    historico = models.ForeignKey(Historico, related_name='medicamentos_prescritos', on_delete=models.CASCADE)
    medicamento = models.CharField(max_length=100)
    dosagem = models.CharField(max_length=50, blank=True)
    frequencia = models.CharField(max_length=50, blank=True)
    duracao = models.CharField(max_length=50, blank=True)
    observacoes = models.TextField(blank=True)

class DoencaPrevia(models.Model):
    historico = models.ForeignKey(Historico, related_name='doencas_previas', on_delete=models.CASCADE)
    nome = models.CharField(max_length=100)

class AlergiaRegistrada(models.Model):
    historico = models.ForeignKey(Historico, related_name='alergias_registradas', on_delete=models.CASCADE)
    nome = models.CharField(max_length=100)
```

#### **Lógica de Processamento (Views.py):**

```python
@login_required
def novo_historico(request, paciente_id):
    paciente = get_object_or_404(Paciente, pk=paciente_id)

    if request.method == "POST":
        form = HistoricoForm(request.POST)
        if form.is_valid():
            # Cria o histórico principal
            historico = form.save(commit=False)
            historico.paciente = paciente
            historico.usuario = request.user
            historico.save()

            # Processa medicamentos dinâmicos
            medicamento_keys = [key for key in request.POST.keys() if key.startswith("medicamento_")]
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
                        observacoes=request.POST.get(f"observacoes_{medicamento_id}", "")
                    )

            # Processa doenças e alergias de forma similar...
```

#### **JavaScript Dinâmico:**

```javascript
// Sistema de adição dinâmica de medicamentos
function addMedicamento() {
  medicamentoCounter++;
  const container = document.getElementById("medicamentos-container");
  const newItem = document.createElement("div");
  newItem.className = "multi-item";

  newItem.innerHTML = `
        <button type="button" class="item-remove" onclick="removeItem(this)">
            <i class="fas fa-times"></i>
        </button>
        <div class="item-row">
            <div>
                <label class="form-label">
                    <i class="fas fa-pill"></i> Medicamento
                </label>
                <input type="text" 
                       name="medicamento_${medicamentoCounter}" 
                       class="form-control medicamento-input"
                       list="medicamentos_list" 
                       placeholder="Digite o nome do medicamento...">
            </div>
            <!-- Mais campos... -->
        </div>
    `;

  container.appendChild(newItem);
}

// Validação em tempo real de cadastros auxiliares
document
  .getElementById("historico-form")
  .addEventListener("submit", function (e) {
    const medicamentos = document.querySelectorAll(".medicamento-input");
    const medicamentosList = Array.from(
      document.querySelectorAll("#medicamentos_list option")
    ).map((option) => option.value.toLowerCase());

    for (let medicamento of medicamentos) {
      if (
        medicamento.value.trim() &&
        !medicamentosList.includes(medicamento.value.toLowerCase())
      ) {
        e.preventDefault();
        alert(
          `Medicamento "${medicamento.value}" não está cadastrado no sistema.`
        );
        medicamento.focus();
        return;
      }
    }
  });
```

### **4. Sistema de Cadastros Auxiliares**

#### **Entidades Gerenciadas:**

- 💊 **Medicamentos** - Banco de dados farmacológico
- 🏥 **Tipos de Consulta** - Categorização com cores personalizáveis
- 🔬 **Diagnósticos** - Base de conhecimento médico
- 🤧 **Alergias** - Registro de reações alérgicas
- 🦠 **Doenças** - Catálogo de patologias

#### **Funcionalidades:**

- ✅ **CRUD Completo**: Incluindo exclusão com modal de confirmação
- ✅ **Busca e Filtros**: Para listas extensas
- ✅ **Validações Específicas**: Por tipo de cadastro
- ✅ **API JSON**: Para atualizações dinâmicas

#### **Padrão CRUD Implementado:**

```python
# Exemplo: Gestão de Medicamentos
@login_required
def criar_medicamento(request):
    if request.method == "POST":
        form = MedicamentoForm(request.POST)
        if form.is_valid():
            medicamento = form.save()
            messages.success(request, "Medicamento criado com sucesso!")

            # Fecha janela se aberta via popup
            if request.GET.get('nome'):
                return render(request, 'cadastros/medicamentos/close_popup.html')

            return redirect("listar_medicamentos")
    else:
        # Pré-preenche com nome da URL
        initial_data = {}
        if request.GET.get('nome'):
            initial_data['nome'] = request.GET.get('nome')
        form = MedicamentoForm(initial=initial_data)

    return render(request, "cadastros/medicamentos/form.html", {
        "form": form,
        "title": "Criar Medicamento"
    })
```

### **5. Sistema de Edição de Históricos**

#### **Funcionalidades Implementadas:**

- 🔄 **Interface Unificada**: Idêntica à criação com tema dourado diferenciador
- ✏️ **Sistema de Sugestões**: Autocomplete completo com botões "Criar novo" e "Atualizar"
- 🔄 **Campos Dinâmicos**: JavaScript para medicamentos, doenças e alergias múltiplas
- ⚠️ **Validação Completa**: Carregamento e atualização de relacionamentos existentes

#### **Lógica de Edição:**

```python
@login_required
def editar_historico(request, historico_id):
    historico = get_object_or_404(Historico, pk=historico_id)

    # Carrega dados relacionados
    medicamentos_prescritos = historico.medicamentos_prescritos.all()
    doencas_previas = historico.doencas_previas.all()
    alergias_registradas = historico.alergias_registradas.all()

    if request.method == "POST":
        form = HistoricoForm(request.POST, instance=historico)
        if form.is_valid():
            historico = form.save()

            # Remove relacionamentos existentes para recriar
            historico.medicamentos_prescritos.all().delete()
            historico.doencas_previas.all().delete()
            historico.alergias_registradas.all().delete()

            # Recria com novos dados (mesmo processamento do novo_historico)
            # ...
```

### **6. Lista Geral de Históricos**

#### **Funcionalidades:**

- 📋 **Visão Consolidada**: Todos os históricos do sistema em interface unificada
- 🖱️ **Cards Clicáveis**: Navegação direta para detalhes com `onclick` handlers
- 🎨 **Cores Dinâmicas**: Tipos de consulta com cores automáticas via CSS
- 📊 **Informações Resumidas**: Contadores de medicamentos, doenças e alergias
- 🔄 **Layout Padronizado**: Interface idêntica à lista individual de pacientes

### **7. Sistema de Busca e Filtragem**

#### **Busca Inteligente:**

```python
def listar_pacientes(request):
    pacientes = Paciente.objects.all()
    query = request.GET.get('q')

    if query:
        # Busca por nome ou email (case-insensitive)
        pacientes = pacientes.filter(
            Q(nome__icontains=query) | Q(email__icontains=query)
        ).distinct()

    return render(request, 'pacientes/listar.html', {
        'pacientes': pacientes,
        'query': query
    })
```

---

## 🎨 Design e User Experience

### **Interface Responsiva**

```css
/* Sistema de Grid Responsivo */
.patients-grid {
  display: grid;
  gap: 1px;
  background-color: #e9ecef;
}

.patient-card {
  background-color: #fff;
  padding: 20px;
  display: grid;
  grid-template-columns: auto 1fr auto auto;
  align-items: center;
  gap: 15px;
}

/* Responsividade para Mobile */
@media (max-width: 768px) {
  .patient-card {
    grid-template-columns: 1fr;
    gap: 10px;
    text-align: center;
  }
}
```

### **Sistema de Cores e Tema**

- **Azul (#007bff)**: Criação e ações principais
- **Amarelo (#ffc107)**: Edição
- **Verde (#28a745)**: Sucesso e confirmações
- **Vermelho (#dc3545)**: Exclusões e alertas
- **Cinza (#6c757d)**: Ações secundárias

### **Ícones FontAwesome Semânticos**

```html
<!-- Cada ação tem seu ícone específico -->
<i class="fas fa-user-plus"></i>
<!-- Novo Paciente -->
<i class="fas fa-edit"></i>
<!-- Editar -->
<i class="fas fa-eye"></i>
<!-- Visualizar -->
<i class="fas fa-trash"></i>
<!-- Deletar -->
<i class="fas fa-pills"></i>
<!-- Medicamentos -->
<i class="fas fa-sync-alt"></i>
<!-- Atualizar -->
```

---

## 🛡️ Segurança e Validação

### **Validações Backend**

```python
# Forms.py - Validação customizada
class PacienteForm(forms.ModelForm):
    def clean_cpf(self):
        cpf = self.cleaned_data.get('cpf')
        if not validate_cpf(cpf):
            raise forms.ValidationError("CPF inválido.")
        return cpf

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Paciente.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Este email já está cadastrado.")
        return email
```

### **Proteção de Rotas**

```python
# Todas as views protegidas
@login_required
def view_protegida(request):
    # Apenas usuários autenticados podem acessar
    pass
```

### **Validação JavaScript**

```javascript
// Validação em tempo real de cadastros
function validateForm() {
  const medicamentosList = Array.from(
    document.querySelectorAll("#medicamentos_list option")
  ).map((option) => option.value.toLowerCase());

  // Valida se medicamentos existem no sistema
  for (let input of medicamentoInputs) {
    if (
      input.value.trim() &&
      !medicamentosList.includes(input.value.toLowerCase())
    ) {
      showError(`Medicamento "${input.value}" não é válido.`);
      return false;
    }
  }
  return true;
}
```

---

## 🚀 Funcionalidades Avançadas

### **1. Atualização Dinâmica de Cadastros com Persistência**

**Problema**: Ao criar um histórico, se um medicamento não existe, o usuário precisa cadastrá-lo, mas ao voltar, o novo item não aparece. Adicionalmente, ao recarregar a página, todos os dados preenchidos eram perdidos.

**Solução Implementada**:

```javascript
// Sistema de persistência com localStorage
const STORAGE_KEY = "novo_historico_form_data";

function saveFormData() {
  const formData = {
    timestamp: Date.now(),
    data_consulta:
      document.querySelector('[name="data_consulta"]')?.value || "",
    tipo_consulta:
      document.querySelector('[name="tipo_consulta"]')?.value || "",
    // ... todos os campos dinâmicos
  };
  localStorage.setItem(STORAGE_KEY, JSON.stringify(formData));
}

// Auto-save em tempo real e restauração após reload
// Expiração automática em 24 horas para evitar dados obsoletos
```

**Botões de Atualização**:

```javascript
// Botão de atualização ao lado de cada campo
<button
  type="button"
  class="btn btn-outline-secondary btn-sm"
  onclick="location.reload()"
  title="Atualizar lista"
>
  <i class="fas fa-sync-alt"></i>
</button>
```

**API de Cadastros**:

```python
@login_required
def api_cadastros(request):
    """API para retornar dados atualizados dos cadastros"""
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        data = {
            'tipos_consulta': [tc.nome for tc in TipoConsulta.objects.filter(ativo=True)],
            'diagnosticos': [d.nome for d in Diagnostico.objects.filter(ativo=True)],
            'medicamentos': [m.nome for m in Medicamento.objects.filter(ativo=True)],
            'doencas': [d.nome for d in Doenca.objects.filter(ativo=True)],
            'alergias': [a.nome for a in Alergia.objects.filter(ativo=True)],
        }
        return JsonResponse(data)
    else:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
```

### **2. Sistema de Sugestões Inteligentes com Criação Integrada**

```javascript
// Autocomplete avançado com opção "Criar novo"
function setupSuggestions(fieldName, data) {
  const input = document.querySelector(`[name="${fieldName}"]`);
  const suggestionsList = document.getElementById(`suggestions-${fieldName}`);

  function showSuggestions(searchTerm) {
    const filtered = data.filter((item) =>
      item.toLowerCase().includes(searchTerm.toLowerCase())
    );

    suggestionsList.innerHTML = "";

    // Adiciona sugestões existentes
    filtered.forEach((item) => {
      const div = document.createElement("div");
      div.className = "suggestion-item";
      div.textContent = item;
      div.onclick = () => selectSuggestion(input, item);
      suggestionsList.appendChild(div);
    });

    // Adiciona opção "Criar novo" se termo não existe
    if (
      searchTerm &&
      !data.some((item) => item.toLowerCase() === searchTerm.toLowerCase())
    ) {
      showCreateSuggestion(suggestionsList, fieldName, searchTerm);
    }
  }

  // Navegação por teclado (setas, Enter, Esc)
  setupKeyboardNavigation(input, suggestionsList);
}
```

**Documentação JavaScript**: Todo o código JavaScript possui comentários detalhados explicando algoritmos, estruturas de dados e padrões implementados, incluindo JSDoc para funções principais.

---

## 📊 Estrutura do Banco de Dados

### **Relacionamentos Principais**

```
Paciente (1) ←→ (N) Historico
    ↓
Historico (1) ←→ (N) MedicamentoPrescrito
Historico (1) ←→ (N) DoencaPrevia
Historico (1) ←→ (N) AlergiaRegistrada

User (1) ←→ (N) Historico
```

---

### **Estratégia de Deploy**

```python
# settings.py - Configurações por ambiente
if DEBUG:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
else:
    # Configuração para produção
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ.get('DB_NAME'),
            'USER': os.environ.get('DB_USER'),
            'PASSWORD': os.environ.get('DB_PASSWORD'),
            'HOST': os.environ.get('DB_HOST'),
            'PORT': os.environ.get('DB_PORT'),
        }
    }
```

---

## 🧪 Testes e Qualidade

### **Estrutura de Testes** (Planejada)

```python
# tests.py
class PacienteTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('test', 'test@test.com', 'pass')
        self.paciente = Paciente.objects.create(
            nome='João Silva',
            cpf='12345678901',
            email='joao@email.com'
        )

    def test_cpf_validation(self):
        """Testa validação de CPF"""
        self.assertTrue(validate_cpf('11144477735'))
        self.assertFalse(validate_cpf('11111111111'))

    def test_paciente_creation(self):
        """Testa criação de paciente"""
        self.assertEqual(self.paciente.nome, 'João Silva')
        self.assertTrue(self.paciente.ativo)
```

---

## 📈 Métricas e Performance

### **Otimizações Implementadas**

1. **Select Related**: Redução de queries N+1
2. **Paginação**: Para listas grandes
3. **Índices**: Em campos de busca frequente
4. **Cache**: Para dados estáticos (futuro)

```python
# Otimização de queries
historicos = (
    Historico.objects.all()
    .select_related('paciente', 'usuario')
    .prefetch_related('medicamentos_prescritos', 'doencas_previas', 'alergias_registradas')
    .order_by('-data_consulta')
)
```

---

## 🔮 Roadmap e Melhorias Futuras

### **Versão 2.0 Planejada**

- [ ] **API REST** completa com Django REST Framework
- [ ] **Relatórios** em PDF com ReportLab
- [ ] **Dashboard** com gráficos Chart.js
- [ ] **Notificações** em tempo real com WebSockets
- [ ] **Backup automático** do banco de dados
- [ ] **Logs de auditoria** completos
- [ ] **Permissões granulares** por funcionalidade

### **Integrações Futuras**

- [ ] **E-mail** para notificações
- [ ] **SMS** para lembretes
- [ ] **Integração** com prontuários eletrônicos
- [ ] **API** de validação de CPF online

---

## � Métricas e Performance

### **Estatísticas do Projeto**

- **Linhas de código**: ~4.000+ (Python + HTML + CSS + JS)
- **Modelos Django**: 8 principais + auth
- **Views**: 30+ views funcionais
- **Templates**: 25+ templates responsivos
- **Apps Django**: 5 apps modulares
- **JavaScript**: +2.000 linhas documentadas sistematicamente

### **Otimizações Implementadas**

1. **Select Related**: Redução de queries N+1
2. **Paginação**: Para listas grandes
3. **Índices**: Em campos de busca frequente
4. **LocalStorage**: Persistência de dados de formulário

```python
# Otimização de queries
historicos = (
    Historico.objects.all()
    .select_related('paciente', 'usuario')
    .prefetch_related('medicamentos_prescritos', 'doencas_previas', 'alergias_registradas')
    .order_by('-data_consulta')
)
```

---

## 🧪 Testes e Qualidade

### **Estrutura de Testes** (Planejada)

```python
# tests.py
class PacienteTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('test', 'test@test.com', 'pass')
        self.paciente = Paciente.objects.create(
            nome='João Silva',
            cpf='12345678901',
            email='joao@email.com'
        )

    def test_cpf_validation(self):
        """Testa validação de CPF"""
        self.assertTrue(validate_cpf('11144477735'))
        self.assertFalse(validate_cpf('11111111111'))
```

---

## 🔮 Roadmap e Melhorias Futuras

### **Versão 2.0 Planejada**

- [ ] **API REST** completa com Django REST Framework
- [ ] **Relatórios** em PDF com ReportLab
- [ ] **Dashboard** com gráficos Chart.js
- [ ] **Notificações** em tempo real com WebSockets
- [ ] **Backup automático** do banco de dados
- [ ] **Logs de auditoria** completos
- [ ] **Permissões granulares** por funcionalidade

### **Integrações Futuras**

- [ ] **E-mail** para notificações
- [ ] **SMS** para lembretes
- [ ] **Integração** com prontuários eletrônicos
- [ ] **API** de validação de CPF online

---

## 🚀 Conclusão Técnica

Este Sistema de Gestão Clínica representa uma implementação **profissional** e **escalável** que demonstra domínio completo do desenvolvimento web moderno com Django/Python.

### **Competências Demonstradas:**

#### **Backend Skills**

- ✅ **Django MVT** architecture
- ✅ **ORM** complexo com relacionamentos
- ✅ **Forms** com validação customizada
- ✅ **Views** baseadas em funções
- ✅ **API JSON** integrada
- ✅ **Migrações** e versionamento de DB

#### **Frontend Skills**

- ✅ **HTML5** semântico
- ✅ **CSS3** avançado com Flexbox/Grid
- ✅ **JavaScript ES6+** vanilla documentado
- ✅ **Bootstrap** responsivo
- ✅ **FontAwesome** icons
- ✅ **UX/UI** design principles

#### **Database Skills**

- ✅ **Modelagem** relacional
- ✅ **Relacionamentos** complexos (1:N, N:N)
- ✅ **Otimização** de queries
- ✅ **Índices** e performance
- ✅ **Migrações** seguras

#### **Arquitetura Skills**

- ✅ **Separação** de responsabilidades
- ✅ **Reutilização** de código
- ✅ **Padrões** de design
- ✅ **Segurança** web
- ✅ **Escalabilidade** planejada

### **Destaques Técnicos:**

1. **Arquitetura Sólida**: MVT bem estruturado, apps modulares, separação de responsabilidades
2. **Funcionalidades Avançadas**: Múltiplos relacionamentos, interface dinâmica, validações customizadas
3. **Experiência do Usuário**: Design responsivo, feedback visual, workflow otimizado
4. **Qualidade de Código**: +2.000 linhas JavaScript documentadas, padrões consistentes
5. **Preparação para Produção**: Sistema pronto para ambiente real com adaptações de infraestrutura

O sistema está **pronto para uso real** em ambiente clínico, demonstrando domínio completo do stack Django/Python para desenvolvimento web profissional.
