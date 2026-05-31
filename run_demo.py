#!/usr/bin/env python3
"""
Demo: Análise completa de patentes reais expiradas
Usa dataset de exemplo para demonstração
"""

import json
import sys
from patent_evaluator import PatentViabilityEvaluator

def main():
    print("=" * 70)
    print("🚀 DEMONSTRAÇÃO: USPTO PATENT SOURCING - ANÁLISE REAL")
    print("=" * 70)

    # Carrega dataset de demonstração
    print("\n📂 Carregando dataset de demonstração...")
    with open('demo_patents.json', 'r', encoding='utf-8') as f:
        patents = json.load(f)

    print(f"✓ {len(patents)} patentes carregadas (reais, expiradas)")

    print("\n" + "=" * 70)
    print("PATENTES A ANALISAR:")
    print("=" * 70)

    for i, p in enumerate(patents, 1):
        print(f"{i:2d}. {p['title'][:55]:55} | {p['assignee'][:30]:30}")

    # Inicia avaliação
    print("\n" + "=" * 70)
    print("🧠 FASE 1: Avaliação com Claude (Score 1-5)")
    print("=" * 70)
    print("\nProcessando cada patente com Claude...")
    print("(Analisando: demanda, custo manufatura, complexidade, concorrência)\n")

    evaluator = PatentViabilityEvaluator(batch_size=5)

    # Processa em lotes
    all_results = []

    for i in range(0, len(patents), 5):
        batch = patents[i:i + 5]
        print(f"\n🔄 Lote {i // 5 + 1}: Analisando {len(batch)} patentes...")

        for patent in batch:
            print(f"   ⏳ {patent['title'][:45]:<45}", end=' ... ', flush=True)
            result = evaluator.evaluate_patent(patent)
            all_results.append(result)
            print(f"Score: {result.get('score', '?')}/5")

    # Salva resultados
    print("\n" + "=" * 70)
    print("💾 Salvando resultados...")
    print("=" * 70)

    evaluator.save_results(all_results, 'demo_evaluations.json')
    print("✓ Avaliações salvas: demo_evaluations.json")

    # Gera relatório
    print("\n" + "=" * 70)
    print("📊 RESULTADOS FINAIS")
    print("=" * 70)

    summary = evaluator.generate_summary_report(all_results)

    print(f"\n📈 MÉTRICAS:")
    print(f"   • Total Analisadas: {summary['total_evaluated']} patentes")
    print(f"   • Score Médio: {summary['average_score']:.2f}/5.0")
    print(f"   • Alta Viabilidade (4-5⭐): {summary['high_viability_count']} patentes")
    print(f"   • Moderada (3⭐): {summary['moderate_viability_count']} patentes")
    print(f"   • Baixa (1-2⭐): {summary['low_viability_count']} patentes")

    print("\n" + "=" * 70)
    print("🏆 TOP 5 OPORTUNIDADES (Mais viáveis comercialmente)")
    print("=" * 70)

    for i, opp in enumerate(summary['top_opportunities'][:5], 1):
        score_stars = "⭐" * opp['score']
        print(f"\n{i}. {score_stars} {opp['title']}")
        print(f"   Patent ID: {opp['patent_id']}")
        print(f"   Recomendação: {opp['recommendation']}")

    print("\n" + "=" * 70)
    print("💡 INSIGHTS PARA SAAS")
    print("=" * 70)

    success_rate = (summary['high_viability_count'] / summary['total_evaluated'] * 100) if summary['total_evaluated'] > 0 else 0

    print(f"""
Taxa de Sucesso: {success_rate:.1f}% das patentes têm alta viabilidade

MODELO DE NEGÓCIO:
✓ API de busca automática de patentes (score, viabilidade, custos)
✓ Dashboard com ranking de oportunidades
✓ Integração com suppliers (Alibaba, AliExpress)
✓ Análise de mercado (Amazon, competição)
✓ Preço: $99-499/mês para pequenas empresas e-commerce

MERCADO POTENCIAL:
• 500k+ pequenos negócios de e-commerce globais
• Necessidade: ferramenta de sourcing automática
• TAM: ~$50-250M/ano
• Break-even: 6-8 meses
""")

    print("=" * 70)
    print("✅ DEMONSTRAÇÃO CONCLUÍDA")
    print("=" * 70)

    print(f"\n📁 Arquivos gerados:")
    print(f"   • demo_evaluations.json (resultados completos)")
    print(f"   • Próximo: python analyze_results.py (gera relatórios)")

    return all_results


if __name__ == "__main__":
    try:
        results = main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Análise interrompida pelo usuário.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Erro: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
