"""
Sistema de Reposição de Estoque - DASA
Usando Programação Dinâmica para otimizar a reposição de insumos

PROBLEMA:
- Estado: quantidade de estoque disponível em cada dia
- Decisão: quanto repor para minimizar custos totais
- Objetivo: minimizar custo de estoque + custo de falta

ABORDAGENS:
1. Recursiva com Memoização (Top-Down)
2. Iterativa com Tabulação (Bottom-Up)
"""

# ============================================================================
# FUNÇÕES DE PROGRAMAÇÃO DINÂMICA
# ============================================================================

# Dicionário global para memoização
memo = {}

def calcular_custo_dia(estoque, demanda, custo_unitario, custo_falta):
    """
    Calcula o custo de um dia baseado no estoque e demanda.

    - Se estoque >= demanda: custo de manter estoque (10% do valor unitário)
    - Se estoque < demanda: custo de falta (penalização por desabastecimento)

    Parâmetros:
    - estoque: quantidade disponível no dia
    - demanda: quantidade necessária no dia
    - custo_unitario: custo de cada unidade
    - custo_falta: penalidade por unidade que faltou
    """
    if estoque >= demanda:
        # Custo de manter estoque (pequeno custo por unidade parada)
        estoque_final = estoque - demanda
        return estoque_final * custo_unitario * 0.1  # 10% do valor como custo de armazenagem
    else:
        # Custo de falta (alto para penalizar desabastecimento)
        falta = demanda - estoque
        return falta * custo_falta


def calcular_custo_recursivo(dia, estoque_atual, demandas, custo_unitario, custo_falta, dias_totais, max_reposicao=500):
    """
    VERSÃO RECURSIVA COM MEMOIZAÇÃO (Top-Down)

    Calcula o custo mínimo a partir de um dia específico.
    Estado: (dia, estoque_atual)
    Decisão: quanto repor (0 a max_reposicao unidades)
    """
    # Caso base: último dia
    if dia >= dias_totais:
        return 0

    # Verifica se já calculamos este estado
    estado = (dia, estoque_atual)
    if estado in memo:
        return memo[estado]

    demanda_dia = demandas[dia]
    custo_minimo = float('inf')

    # Calcula demandas futuras para definir limite inteligente de reposição
    demanda_restante = sum(demandas[dia:])
    limite_reposicao = min(max_reposicao, max(101, demanda_restante - estoque_atual + 50))

    # Testa diferentes quantidades de reposição
    for reposicao in range(0, limite_reposicao, 5):  # Incrementos de 5 para simplificar
        # Custo de comprar
        custo_compra = reposicao * custo_unitario

        # Novo estoque após reposição
        novo_estoque = estoque_atual + reposicao

        # Custo do dia atual (agora passando custo_falta!)
        custo_dia = calcular_custo_dia(novo_estoque, demanda_dia, custo_unitario, custo_falta)

        # Estoque restante para próximo dia
        estoque_proximo = max(0, novo_estoque - demanda_dia)

        # Custo total: compra + dia atual + custos futuros (recursão)
        custo_total = custo_compra + custo_dia + calcular_custo_recursivo(
            dia + 1, estoque_proximo, demandas, custo_unitario, custo_falta, dias_totais
        )

        custo_minimo = min(custo_minimo, custo_total)

    # Memoriza o resultado
    memo[estado] = custo_minimo
    return custo_minimo


def calcular_custo_iterativo(estoque_inicial, demandas, custo_unitario, custo_falta):
    """
    VERSÃO ITERATIVA COM TABULAÇÃO (Bottom-Up)

    Constrói a tabela de custos do último dia para o primeiro.
    """
    dias_totais = len(demandas)
    # Calcula limite de estoque baseado na demanda máxima + margem
    demanda_maxima = max(demandas)
    max_estoque = max(500, estoque_inicial + demanda_maxima + 100)  # Margem de segurança

    # Tabela DP: dp[dia][estoque] = custo mínimo
    dp = [[float('inf')] * (max_estoque + 1) for _ in range(dias_totais + 1)]

    # Caso base: dia final, custo = 0
    for estoque in range(max_estoque + 1):
        dp[dias_totais][estoque] = 0

    # Preenche tabela do último dia para o primeiro (bottom-up)
    for dia in range(dias_totais - 1, -1, -1):
        demanda_dia = demandas[dia]

        for estoque_atual in range(max_estoque + 1):
            custo_minimo = float('inf')

            # Calcula demandas futuras para definir limite inteligente
            demanda_restante = sum(demandas[dia:])
            limite_reposicao = min(500, max(101, demanda_restante - estoque_atual + 50))

            # Testa diferentes reposições
            for reposicao in range(0, min(limite_reposicao, max_estoque - estoque_atual + 1), 5):
                custo_compra = reposicao * custo_unitario
                novo_estoque = estoque_atual + reposicao

                if novo_estoque > max_estoque:
                    break

                # Agora passando custo_falta!
                custo_dia = calcular_custo_dia(novo_estoque, demanda_dia, custo_unitario, custo_falta)
                estoque_proximo = max(0, min(novo_estoque - demanda_dia, max_estoque))

                custo_total = custo_compra + custo_dia + dp[dia + 1][estoque_proximo]
                custo_minimo = min(custo_minimo, custo_total)

            dp[dia][estoque_atual] = custo_minimo

    return dp[0][estoque_inicial]


def calcular_reposicao_otima(estoque_atual, demandas, custo_unitario, custo_falta):
    """
    Calcula a quantidade ótima de reposição para a próxima semana.
    Usa a abordagem iterativa para encontrar a melhor decisão.
    """
    melhor_reposicao = 0
    custo_minimo = float('inf')

    # Calcula demanda total para definir limite de teste
    demanda_total = sum(demandas)
    # Testa até: demanda_total - estoque_atual + margem de segurança (50%)
    limite_reposicao = max(300, int((demanda_total - estoque_atual) * 1.5))

    # Testa diferentes quantidades de reposição
    for reposicao in range(0, limite_reposicao + 1, 5):
        # Simula o custo total da semana com esta reposição
        estoque_temp = estoque_atual + reposicao
        custo_total = reposicao * custo_unitario

        for demanda in demandas:
            # Agora passando custo_falta!
            custo_total += calcular_custo_dia(estoque_temp, demanda, custo_unitario, custo_falta)
            estoque_temp = max(0, estoque_temp - demanda)

        if custo_total < custo_minimo:
            custo_minimo = custo_total
            melhor_reposicao = reposicao

    return melhor_reposicao, custo_minimo


# ============================================================================
# INTERFACE COM USUÁRIO
# ============================================================================

def main():
    print("=" * 60)
    print("SISTEMA DE REPOSIÇÃO DE ESTOQUE - DASA")
    print("Otimização usando Programação Dinâmica")
    print("=" * 60)
    print()

    # Coleta de dados
    try:
        estoque_atual = int(input("Quantas unidades você tem no estoque atualmente? "))
        custo_unitario = float(input("Qual o custo por unidade (R$)? "))

        print("\n--- CUSTO DE FALTA ---")
        print("Quando falta insumo, há custos operacionais (retrabalho, atraso, etc.)")
        print("Recomendação: use um valor 3-10x maior que o custo unitário")
        custo_falta = float(input(f"Qual o custo de falta por unidade (R$)? [sugestão: {custo_unitario * 5:.2f}] "))

        print("\nAgora, informe a demanda histórica dos últimos 7 dias:")
        demandas = []
        dias_semana = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]

        for dia in dias_semana:
            demanda = int(input(f"  {dia}: "))
            demandas.append(demanda)

    except ValueError:
        print("\nErro: Por favor, insira valores numéricos válidos.")
        return

    print("\n" + "=" * 60)
    print("PROCESSANDO DADOS...")
    print("=" * 60)

    # Calcula estatísticas da demanda
    demanda_media = sum(demandas) / len(demandas)
    demanda_maxima = max(demandas)
    demanda_total = sum(demandas)

    print(f"\nDemanda média diária: {demanda_media:.1f} unidades")
    print(f"Demanda máxima: {demanda_maxima} unidades")
    print(f"Demanda total semanal: {demanda_total} unidades")
    print(f"Custo unitário: R$ {custo_unitario:.2f}")
    print(f"Custo de falta: R$ {custo_falta:.2f} (penalização por desabastecimento)")

    # Aviso para demandas extremas
    if demanda_maxima > estoque_atual * 1.5:
        print(f"\n⚠ ATENÇÃO: Demanda máxima ({demanda_maxima}) é muito maior que estoque inicial ({estoque_atual})")
        print(f"  Isso pode exigir reposições maiores e aumentar tempo de processamento.")

    # Limpa memoização para nova execução
    memo.clear()

    # ABORDAGEM 1: Recursiva com Memoização
    print("\n" + "-" * 60)
    print("MÉTODO 1: Recursão com Memoização (Top-Down)")
    print("-" * 60)

    # Calcula limite máximo de reposição baseado na demanda
    max_reposicao = max(500, int(demanda_total * 1.5))
    custo_recursivo = calcular_custo_recursivo(0, estoque_atual, demandas, custo_unitario, custo_falta, len(demandas), max_reposicao)
    print(f"Custo mínimo calculado: R$ {custo_recursivo:.2f}")
    print(f"Estados calculados (memoizados): {len(memo)}")

    # ABORDAGEM 2: Iterativa com Tabulação
    print("\n" + "-" * 60)
    print("MÉTODO 2: Tabulação Iterativa (Bottom-Up)")
    print("-" * 60)
    custo_iterativo = calcular_custo_iterativo(estoque_atual, demandas, custo_unitario, custo_falta)
    print(f"Custo mínimo calculado: R$ {custo_iterativo:.2f}")

    # Verificação de consistência
    print("\n" + "-" * 60)
    print("VERIFICAÇÃO DE CONSISTÊNCIA")
    print("-" * 60)
    diferenca = abs(custo_recursivo - custo_iterativo)
    if diferenca < 0.01:
        print("✓ Ambos os métodos produziram o MESMO resultado!")
    else:
        print(f"⚠ Diferença encontrada: R$ {diferenca:.2f}")

    # Recomendação de reposição
    print("\n" + "=" * 60)
    print("RECOMENDAÇÃO DE REPOSIÇÃO PARA PRÓXIMA SEMANA")
    print("=" * 60)
    print("(Considerando UMA reposição única no início da semana)")

    reposicao_otima, custo_otimo = calcular_reposicao_otima(estoque_atual, demandas, custo_unitario, custo_falta)

    print(f"\nQuantidade ótima a repor: {reposicao_otima} unidades")
    print(f"Custo estimado da semana: R$ {custo_otimo:.2f}")
    print(f"Estoque após reposição: {estoque_atual + reposicao_otima} unidades")

    # Verifica se a reposição cobre toda a demanda
    estoque_final_teorico = estoque_atual + reposicao_otima - demanda_total
    if estoque_final_teorico >= 0:
        print(f"✓ Esta reposição COBRE toda a demanda (sobram {estoque_final_teorico} unidades)")
    else:
        print(f"⚠ Esta reposição NÃO cobre toda a demanda (faltam {abs(estoque_final_teorico)} unidades)")
        print(f"  Motivo: O algoritmo calculou que é mais barato deixar faltar")
        print(f"  do que comprar e armazenar o excedente.")

    # Breakdown detalhado dos custos
    print("\n--- Breakdown do Custo Estimado ---")
    custo_compra_total = reposicao_otima * custo_unitario
    print(f"Custo de compra: {reposicao_otima} × R$ {custo_unitario:.2f} = R$ {custo_compra_total:.2f}")

    estoque_temp = estoque_atual + reposicao_otima
    custo_operacional = 0
    custo_faltas = 0

    for i, demanda in enumerate(demandas):
        custo_dia_val = calcular_custo_dia(estoque_temp, demanda, custo_unitario, custo_falta)
        if estoque_temp >= demanda:
            custo_operacional += custo_dia_val
        else:
            custo_faltas += custo_dia_val
        estoque_temp = max(0, estoque_temp - demanda)

    print(f"Custo de armazenagem: R$ {custo_operacional:.2f}")
    print(f"Custo de faltas: R$ {custo_faltas:.2f}")
    print(f"TOTAL: R$ {custo_compra_total + custo_operacional + custo_faltas:.2f}")

    # Simulação
    print("\n" + "-" * 60)
    print("SIMULAÇÃO DA SEMANA COM REPOSIÇÃO ÓTIMA")
    print("-" * 60)

    estoque_simulado = estoque_atual + reposicao_otima
    for i, dia in enumerate(dias_semana):
        demanda = demandas[i]
        status = "✓ OK" if estoque_simulado >= demanda else "✗ FALTA"
        print(f"{dia}: Estoque={estoque_simulado} | Demanda={demanda} | {status}")
        estoque_simulado = max(0, estoque_simulado - demanda)

    print(f"\nEstoque final da semana: {estoque_simulado} unidades")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()