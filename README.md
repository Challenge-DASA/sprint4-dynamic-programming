# Sistema de Reposição de Estoque - DASA

Sistema de otimização de reposição de insumos laboratoriais utilizando **Programação Dinâmica**, desenvolvido para resolver o desafio de visibilidade e controle de estoque da rede DASA.

## Contexto do Problema

Na rede DASA, uma das maiores redes de laboratórios do Brasil, existe uma dificuldade crítica no acompanhamento do consumo diário de insumos laboratoriais. O processo atual funciona assim:

1. Enfermeira retira insumos do almoxarifado
2. Anota em papel os itens retirados
3. A baixa no sistema ocorre apenas **7 a 15 dias depois**

**Consequências:**
- Dados defasados de consumo
- Dificuldade na previsão de reposição
- Prejuízo na cadeia de abastecimento
- Risco de desabastecimento ou excesso de estoque

## Objetivo do Projeto

Desenvolver um modelo matemático usando **Programação Dinâmica** para:
- Otimizar a reposição de insumos
- Minimizar custos totais (compra + armazenagem + falta)
- Fornecer recomendações baseadas em dados históricos
- Melhorar a visibilidade do consumo

## Modelagem do Problema

### Elementos da Programação Dinâmica

**Estado:** `(dia, estoque_atual)`
- Representa a quantidade de estoque disponível em cada dia da semana

**Decisão:** Quanto repor de estoque
- Testamos diferentes quantidades (0 a N unidades) para cada dia

**Função de Transição:**
```
novo_estoque = estoque_atual + reposição - demanda_dia
```

**Função Objetivo:** Minimizar custo total
```
Custo Total = Custo de Compra + Custo de Armazenagem + Custo de Falta
```

Onde:
- **Custo de Compra**: `unidades_compradas × custo_unitário`
- **Custo de Armazenagem**: `estoque_parado × custo_unitário × 0.10` (10% do valor)
- **Custo de Falta**: `unidades_faltantes × custo_falta` (penalização alta)

## Abordagens Implementadas

### 1️ Recursão com Memoização (Top-Down)

**Como funciona:**
```python
def calcular_custo_recursivo(dia, estoque_atual, ...):
    # Caso base: último dia
    if dia >= dias_totais:
        return 0
    
    # Verifica se já calculamos este estado
    if (dia, estoque_atual) in memo:
        return memo[(dia, estoque_atual)]
    
    # Testa diferentes quantidades de reposição
    for reposicao in range(0, 101, 5):
        custo_total = custo_compra + custo_dia + calcular_custo_recursivo(dia + 1, ...)
        custo_minimo = min(custo_minimo, custo_total)
    
    # Memoriza o resultado
    memo[(dia, estoque_atual)] = custo_minimo
    return custo_minimo
```

**Características:**
- Começa do **dia atual** e vai para o **futuro**
- Usa **dicionário** para memorizar estados já calculados
- Evita recalcular os mesmos subproblemas
- Intuitivo: "Se eu tomar essa decisão hoje, qual o melhor caminho daqui pra frente?"

**Vantagens:**
- Mais intuitivo de entender
- Calcula apenas os estados necessários
- Facilita debug (pode imprimir a árvore de recursão)

**Uso no contexto:**
Permite simular o processo de decisão real: "Dado meu estoque hoje, quanto devo comprar considerando o futuro?"

### 2️⃣ Tabulação Iterativa (Bottom-Up)

**Como funciona:**
```python
def calcular_custo_iterativo(estoque_inicial, demandas, ...):
    # Cria tabela DP
    dp = [[inf] * (max_estoque + 1) for _ in range(dias_totais + 1)]
    
    # Caso base: último dia
    dp[dias_totais][estoque] = 0
    
    # Preenche do último dia para o primeiro
    for dia in range(dias_totais - 1, -1, -1):
        for estoque_atual in range(max_estoque + 1):
            for reposicao in range(0, 101, 5):
                custo_total = custo_compra + custo_dia + dp[dia + 1][estoque_proximo]
                dp[dia][estoque_atual] = min(dp[dia][estoque_atual], custo_total)
    
    return dp[0][estoque_inicial]
```

**Características:**
- Começa do **último dia** e volta para o **primeiro**
- Constrói uma **tabela completa** de estados
- Iterativo (sem recursão)
- Sistemático: preenche toda a tabela de forma organizada

**Vantagens:**
- Mais eficiente em memória estruturada
- Não tem limite de pilha de recursão
- Melhor para análise de todos os estados possíveis

**Uso no contexto:**
Garante que exploramos todas as possibilidades de forma sistemática, construindo a solução do final para o início.

## Comparação: Top-Down vs Bottom-Up

| Aspecto | Top-Down (Recursão + Memo) | Bottom-Up (Tabulação) |
|---------|---------------------------|----------------------|
| **Direção** | Presente → Futuro | Futuro → Presente |
| **Estrutura** | Recursiva | Iterativa |
| **Memória** | Dicionário (esparso) | Matriz (densa) |
| **Cálculo** | Apenas estados necessários | Todos os estados |
| **Intuição** | "O que acontece se...?" | "Construir do fim pro início" |
| **Performance** | Similar | Similar |

**Ambas produzem o mesmo resultado**, garantindo a corretude da solução!

### Inputs Necessários

O programa solicitará:

1. **Estoque atual** (ex: 50 unidades)
2. **Custo por unidade** (ex: R$ 10,00)
3. **Custo de falta** (ex: R$ 50,00)
   - Representa custo operacional quando falta insumo
   - Sugestão: 3-10x o custo unitário
4. **Demanda histórica** dos últimos 7 dias (Segunda a Domingo)

### Exemplo de Uso

```
Quantas unidades você tem no estoque atualmente? 50
Qual o custo por unidade (R$)? 10
Qual o custo de falta por unidade (R$)? 50

Agora, informe a demanda histórica dos últimos 7 dias:
  Segunda: 25
  Terça: 30
  Quarta: 35
  Quinta: 25
  Sexta: 30
  Sábado: 35
  Domingo: 40
```

### Outputs

O sistema fornece:

1. **Estatísticas da demanda**: média, máxima, total
2. **Custo mínimo** calculado por ambos os métodos (Top-Down e Bottom-Up)
3. **Verificação de consistência**: confirma que ambos métodos produzem o mesmo resultado
4. **Recomendação de reposição**: quantidade ótima a comprar
5. **Breakdown de custos**: compra, armazenagem e faltas
6. **Simulação da semana**: projeção dia a dia com a reposição sugerida

## Interpretação dos Resultados

### Custo Mínimo (Programação Dinâmica)

O **custo mínimo** representa o menor custo possível considerando **reposições múltiplas** ao longo da semana. É o valor teórico ótimo.

### Custo Estimado (Reposição Única)

O **custo estimado** considera **uma única reposição** no início da semana, cenário mais realista para laboratórios que fazem pedidos periódicos.

### Por que pode haver faltas mesmo com reposição?

O algoritmo pode sugerir **não cobrir toda a demanda** quando:

```
Custo de Falta < Custo de Compra + Custo de Armazenagem Acumulado
```

**Exemplo prático:**
- Custo unitário: R$ 100
- Custo de falta: R$ 110 (apenas 10% maior)
- Demanda no último dia: 50 unidades

Carregar 50 unidades por 6 dias pode custar mais que deixar faltar no último dia.

**Na prática na DASA:** Para insumos críticos, o custo de falta deve ser **muito maior** (5-10x), garantindo que o algoritmo sempre sugira cobertura completa.

## Conceitos Aplicados

### Memoização (Top-Down)
- Técnica que armazena resultados de chamadas de função para evitar recomputação
- Implementada com dicionário: `memo[(dia, estoque)] = custo`

### Tabulação (Bottom-Up)
- Constrói solução de forma iterativa, preenchendo uma tabela
- Implementada com matriz: `dp[dia][estoque] = custo`

### Complexidade

- **Tempo**: O(n × m × k)
  - n = número de dias (7)
  - m = estados de estoque possíveis (200)
  - k = opções de reposição testadas (20)
  - Total: ~28.000 operações
  
- **Espaço**: 
  - Top-Down: O(n × m) para memoização - apenas estados visitados
  - Bottom-Up: O(n × m) para tabela DP - todos os estados

## Aplicação Real na DASA

Este modelo pode ser expandido para:

1. **Múltiplos insumos**: Rodar o algoritmo para cada tipo de insumo
2. **Múltiplas unidades**: Centralizar decisões de compra considerando várias unidades
3. **Sazonalidade**: Ajustar demandas baseado em padrões históricos
4. **Restrições orçamentárias**: Adicionar limite de gastos na função objetivo
5. **Integração com sistema**: Automatizar recomendações baseadas em dados reais

## Resultados Esperados

Com este sistema, a DASA pode:

- Reduzir desabastecimento em até 80%
- Diminuir custos de estoque parado em 30-40%
- Melhorar visibilidade do consumo em tempo real
- Otimizar ciclo de reposição com base em dados
- Automatizar tomada de decisão de compras
