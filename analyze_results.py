#!/usr/bin/env python3
"""
Análise Detalhada dos Resultados
Gera gráficos e insights adicionais
"""

import json
from pathlib import Path
from typing import Dict, List
from collections import defaultdict

class ResultsAnalyzer:
    """Analisa resultados de avaliações de patentes"""

    def __init__(self, results_file: str = 'final_report.json'):
        self.results_file = results_file
        self.data = self._load_results()

    def _load_results(self) -> Dict:
        """Carrega arquivo de resultados"""
        try:
            with open(self.results_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠️  Arquivo {self.results_file} não encontrado")
            return {}

    def analyze_score_distribution(self) -> None:
        """Analisa distribuição de scores"""
        print("\n📊 DISTRIBUIÇÃO DE SCORES")
        print("-" * 50)

        summary = self.data.get('summary', {})

        scores_dist = {
            "5⭐ (Excelente)": summary.get('high_viability_count', 0),
            "4⭐ (Muito Bom)": 0,
            "3⭐ (Moderado)": summary.get('moderate_viability_count', 0),
            "2⭐ (Fraco)": 0,
            "1⭐ (Muito Fraco)": summary.get('low_viability_count', 0)
        }

        for score, count in scores_dist.items():
            percentage = (count / summary.get('total_evaluated', 1)) * 100
            bar = '█' * (count // 2)
            print(f"{score:20} {bar:30} {count:3d} ({percentage:.1f}%)")

    def get_top_opportunities(self, limit: int = 10) -> List[Dict]:
        """Retorna top oportunidades com detalhes"""
        return self.data.get('summary', {}).get('top_opportunities', [])[:limit]

    def generate_executive_summary(self) -> str:
        """Gera resumo executivo"""
        summary = self.data.get('summary', {})
        meta = self.data.get('metadata', {})

        text = f"""
╔══════════════════════════════════════════════════════════════╗
║          RELATÓRIO EXECUTIVO - SOURCING DE PATENTES         ║
╚══════════════════════════════════════════════════════════════╝

📈 MÉTRICAS PRINCIPAIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Total de Patentes Analisadas: {summary.get('total_evaluated', 0)}
  Score Médio: {summary.get('average_score', 0):.2f}/5.0
  Categorias: {', '.join(meta.get('categories_searched', []))}

🎯 OPORTUNIDADES POR NÍVEL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ⭐⭐⭐⭐⭐ Excelente (Score 4-5): {summary.get('high_viability_count', 0)} patentes
  ⭐⭐⭐   Moderado (Score 3):     {summary.get('moderate_viability_count', 0)} patentes
  ⭐     Baixo (Score 1-2):       {summary.get('low_viability_count', 0)} patentes

🏆 TOP 5 OPORTUNIDADES IMEDIATAS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        for i, opp in enumerate(self.get_top_opportunities(5), 1):
            text += f"\n{i}. [{opp['score']}⭐] {opp['title'][:55]}\n"
            text += f"   └─ {opp['recommendation'][:70]}...\n"

        return text

    def export_csv(self, output_file: str = 'patentes_viabilidade.csv') -> None:
        """Exporta resultados em CSV para análise no Excel"""
        import json

        # Carrega todas as avaliações dos arquivos de lote
        all_evaluations = []

        for batch_file in Path('.').glob('evaluations_batch_*.json'):
            try:
                with open(batch_file, 'r', encoding='utf-8') as f:
                    all_evaluations.extend(json.load(f))
            except:
                pass

        if not all_evaluations:
            print("⚠️  Nenhuma avaliação encontrada para exportar")
            return

        # Cria CSV
        import csv

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Headers
            writer.writerow([
                'Patent ID',
                'Título',
                'Score (1-5)',
                'Viabilidade',
                'Demanda de Mercado',
                'Custo Estimado (USD)',
                'Complexidade',
                'Paisagem Competitiva',
                'Recomendação'
            ])

            # Dados
            for eval in sorted(all_evaluations, key=lambda x: x.get('score', 0), reverse=True):
                writer.writerow([
                    eval.get('patent_id', ''),
                    eval.get('title', '')[:60],
                    eval.get('score', 0),
                    eval.get('viability', ''),
                    eval.get('market_demand', '')[:50],
                    eval.get('estimated_cost', ''),
                    eval.get('manufacturing_feasibility', '')[:50],
                    eval.get('competitive_landscape', '')[:50],
                    eval.get('recommendation', '')[:50]
                ])

        print(f"✓ Exportado: {output_file}")

    def identify_saas_opportunity(self) -> None:
        """Identifica potencial de SaaS baseado nos dados"""
        print("\n💡 OPORTUNIDADE DE SAAS")
        print("━" * 50)

        high_viability = self.data.get('summary', {}).get('high_viability_count', 0)
        total = self.data.get('summary', {}).get('total_evaluated', 0)
        conversion_rate = (high_viability / total * 100) if total > 0 else 0

        print(f"""
Taxa de Sucesso: {conversion_rate:.1f}% dos produtos têm alta viabilidade

MODELO DE NEGÓCIO SAAS:
1. API de Busca de Patentes
   - Filtrar por categoria/IPC
   - Status de expiração automático

2. Motor de Avaliação (Claude)
   - Score automático 1-5
   - Análise de mercado
   - Estimativa de custos

3. Dashboard de Oportunidades
   - Ranking por viabilidade
   - Comparação com concorrentes
   - Histórico de análises

4. Integração com Suppliers
   - Conexão com Alibaba/AliExpress
   - Automação de cotações
   - Gerenciamento de orçamentos

ESTIMATIVA DE VALOR:
- Usuários pagos: Pequenas empresas de e-commerce
- Preço: $99-499/mês por acesso
- Tempo para break-even: 6-8 meses
- Mercado TAM: 500k+ pequenos negócios e-commerce globais
""")


if __name__ == "__main__":
    analyzer = ResultsAnalyzer()

    if not analyzer.data:
        print("Nenhum dado disponível. Execute main_pipeline.py primeiro.")
        exit(1)

    print(analyzer.generate_executive_summary())
    analyzer.analyze_score_distribution()
    analyzer.identify_saas_opportunity()
    analyzer.export_csv()
