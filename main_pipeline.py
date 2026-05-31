#!/usr/bin/env python3
"""
Pipeline Principal: USPTO Patent Sourcing
Coleta → Filtragem → Avaliação → Relatório
"""

import json
import sys
from pathlib import Path
from patent_collector import USPTOPatentCollector
from patent_evaluator import PatentViabilityEvaluator

def main():
    print("=" * 60)
    print("USPTO PATENT SOURCING PIPELINE")
    print("=" * 60)

    # 1. COLETA DE PATENTES
    print("\n[1/4] Coletando patentes expiradas...")
    print("-" * 60)

    collector = USPTOPatentCollector()

    categories_to_search = ['casa', 'cozinha', 'pet', 'ferramentas', 'jardim']
    all_codes = []

    for cat in categories_to_search:
        print(f"  • {cat.upper()}: {', '.join(collector.categories[cat])}")
        all_codes.extend(collector.categories[cat])

    print(f"\nTotal de {len(all_codes)} códigos IPC para buscar\n")

    # Coleta patentes (limite inicial: 100 para teste)
    patents = collector.search_expired_patents(all_codes[:8], limit=100)

    if not patents:
        print("❌ Nenhuma patente encontrada. Verifique conectividade com USPTO API.")
        return

    print(f"✓ {len(patents)} patentes coletadas")

    # 2. FILTRAGEM
    print("\n[2/4] Filtrando patentes por categoria...")
    print("-" * 60)

    filtered_patents = collector.filter_by_categories(patents, categories_to_search)
    print(f"✓ {len(filtered_patents)} patentes após filtragem")

    if not filtered_patents:
        print("⚠️  Nenhuma patente passou nos filtros. Usando todas as coletadas.")
        filtered_patents = patents

    # 3. AVALIAÇÃO
    print("\n[3/4] Avaliando viabilidade comercial (Claude)...")
    print("-" * 60)

    evaluator = PatentViabilityEvaluator(batch_size=50)

    # Processa em lotes
    results = evaluator.process_patents_in_batches(filtered_patents[:50])  # Primeiras 50 para demo

    # 4. RELATÓRIO
    print("\n[4/4] Gerando relatório consolidado...")
    print("-" * 60)

    summary = evaluator.generate_summary_report(results)

    # Salva resultados finais
    with open('final_report.json', 'w', encoding='utf-8') as f:
        json.dump({
            "metadata": {
                "total_patents_analyzed": summary['total_evaluated'],
                "categories_searched": categories_to_search,
                "timestamp": __import__('datetime').datetime.now().isoformat()
            },
            "summary": summary,
            "top_10_opportunities": summary['top_opportunities']
        }, f, ensure_ascii=False, indent=2)

    # Imprime resumo
    print("\n" + "=" * 60)
    print("RESUMO FINAL")
    print("=" * 60)
    print(f"📊 Total Analisadas: {summary['total_evaluated']} patentes")
    print(f"⭐ Score Médio: {summary['average_score']:.2f}/5.0")
    print(f"🔥 Alta Viabilidade (4-5): {summary['high_viability_count']} patentes")
    print(f"✓ Moderada (3): {summary['moderate_viability_count']} patentes")
    print(f"✗ Baixa (1-2): {summary['low_viability_count']} patentes")

    print("\n🏆 TOP 5 OPORTUNIDADES:")
    print("-" * 60)

    for i, opp in enumerate(summary['top_opportunities'][:5], 1):
        print(f"\n{i}. {opp['title'][:50]}...")
        print(f"   Score: {'⭐' * opp['score']}/5")
        print(f"   Recomendação: {opp['recommendation'][:80]}...")

    print("\n" + "=" * 60)
    print("✓ Arquivos gerados:")
    print("  • evaluations_batch_*.json (avaliações por lote)")
    print("  • final_report.json (relatório consolidado)")
    print("=" * 60)

    return results


if __name__ == "__main__":
    try:
        results = main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrompido pelo usuário.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Erro: {str(e)}")
        sys.exit(1)
