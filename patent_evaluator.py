import json
from typing import List, Dict
from anthropic import Anthropic
import os

class PatentViabilityEvaluator:
    """Avalia viabilidade comercial de patentes expiradas (nota 1-5)"""

    def __init__(self, batch_size: int = 50):
        self.client = Anthropic()
        self.batch_size = batch_size
        self.evaluation_criteria = {
            'market_demand': 'Há demanda de mercado?',
            'manufacturing_cost': 'Custo de fabricação viável?',
            'production_complexity': 'Complexidade de manufatura?',
            'market_validation': 'Existe versão similar no mercado?',
            'profit_margin': 'Margem de lucro potencial?'
        }

    def evaluate_patent(self, patent: Dict) -> Dict:
        """
        Avalia viabilidade comercial de uma patente (1-5)

        Critérios:
        1 = Não viável (muito complexo, sem mercado, custo alto)
        2 = Viável mas difícil (especializado, nicho pequeno)
        3 = Viável moderadamente (bom mercado, fabricação normal)
        4 = Altamente viável (produto simples, demanda clara)
        5 = Excelente (consumidor final, fácil manufatura, alto valor)
        """

        title = patent.get('title', 'Unknown')
        abstract = patent.get('abstract', '')[:500]  # Primeiros 500 chars
        assignee = patent.get('assignee', 'Unknown')

        prompt = f"""Você é um especialista em análise comercial de patentes expiradas.

PATENTE A ANALISAR:
- Título: {title}
- Resumo: {abstract}
- Empresa Original: {assignee}

TAREFA: Avalie a viabilidade comercial de FABRICAR E VENDER este produto (baseado na patente expirada) em 2026.

Considere:
1. **Demanda de Mercado**: O produto tem consumidores?
2. **Custo de Fabricação**: Pode ser feito na China/Alibaba economicamente?
3. **Complexidade**: Quantas peças? Tecnologia complexa ou simples?
4. **Mercado Existente**: Já existe produto similar no Amazon/AliExpress?
5. **Margem de Lucro**: Potencial para 100-300% markup?

Responda em JSON com:
{{
    "score": <1-5>,
    "viability": "<baixa|moderada|alta|muito alta>",
    "market_demand": "<descrição>",
    "manufacturing_feasibility": "<descrição>",
    "estimated_cost": "<faixa de custo estimado em USD>",
    "competitive_landscape": "<já existe similar?>",
    "profit_potential": "<descrição>",
    "key_challenges": ["<desafio 1>", "<desafio 2>"],
    "recommendation": "<recomendação final>"
}}"""

        try:
            response = self.client.messages.create(
                model="claude-opus-4-8",
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extrai JSON da resposta
            response_text = response.content[0].text

            # Tenta encontrar JSON na resposta
            try:
                start = response_text.find('{')
                end = response_text.rfind('}') + 1
                json_str = response_text[start:end]
                evaluation = json.loads(json_str)
            except:
                # Fallback com análise manual se Claude não retorna JSON perfeito
                evaluation = {
                    "score": 3,
                    "viability": "moderada",
                    "market_demand": "Necessário análise manual",
                    "manufacturing_feasibility": "Necessário análise manual",
                    "estimated_cost": "Desconhecido",
                    "competitive_landscape": "Necessário verificar",
                    "profit_potential": "Necessário análise",
                    "key_challenges": ["Análise incompleta"],
                    "recommendation": "Revisar análise"
                }

            return {
                **patent,
                **evaluation
            }

        except Exception as e:
            print(f"Erro ao avaliar {patent.get('patent_id')}: {str(e)}")
            return {
                **patent,
                "score": 0,
                "error": str(e)
            }

    def evaluate_batch(self, patents: List[Dict]) -> List[Dict]:
        """Avalia um lote de patentes"""
        evaluated = []

        print(f"Avaliando {len(patents)} patentes...")
        for i, patent in enumerate(patents, 1):
            print(f"  [{i}/{len(patents)}] {patent.get('title', 'Unknown')[:50]}...", end='')
            result = self.evaluate_patent(patent)
            evaluated.append(result)
            print(f" → Score: {result.get('score', '?')}")

        return evaluated

    def process_patents_in_batches(self, patents: List[Dict]) -> List[Dict]:
        """Processa patentes em lotes de 50"""
        all_results = []

        for i in range(0, len(patents), self.batch_size):
            batch = patents[i:i + self.batch_size]
            print(f"\n📦 Processando lote {i // self.batch_size + 1} ({len(batch)} patentes)...")

            results = self.evaluate_batch(batch)
            all_results.extend(results)

            # Salva progresso
            self.save_results(all_results, f'evaluations_batch_{i // self.batch_size + 1}.json')

        return all_results

    def save_results(self, results: List[Dict], filename: str = 'evaluations.json'):
        """Salva avaliações em arquivo JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

    def generate_summary_report(self, results: List[Dict]) -> Dict:
        """Gera relatório resumido das avaliações"""
        scores = [r.get('score', 0) for r in results if r.get('score')]

        high_viability = [r for r in results if r.get('score', 0) >= 4]
        moderate_viability = [r for r in results if r.get('score', 0) == 3]
        low_viability = [r for r in results if r.get('score', 0) <= 2]

        return {
            "total_evaluated": len(results),
            "average_score": sum(scores) / len(scores) if scores else 0,
            "high_viability_count": len(high_viability),
            "moderate_viability_count": len(moderate_viability),
            "low_viability_count": len(low_viability),
            "top_opportunities": [
                {
                    "patent_id": r.get('patent_id'),
                    "title": r.get('title'),
                    "score": r.get('score'),
                    "recommendation": r.get('recommendation')
                }
                for r in sorted(results, key=lambda x: x.get('score', 0), reverse=True)[:10]
            ]
        }


if __name__ == "__main__":
    # Teste com dados de exemplo
    sample_patents = [
        {
            "patent_id": "US6789123",
            "title": "Vaso com Sistema de Irrigação Automática",
            "abstract": "Um vaso de plantas com sistema de irrigação automática que mantém o nível de umidade do solo.",
            "assignee": "Green Tech Inc"
        }
    ]

    evaluator = PatentViabilityEvaluator()
    results = evaluator.evaluate_batch(sample_patents)

    print("\n" + "="*50)
    print("RESULTADOS DA AVALIAÇÃO")
    print("="*50)

    for result in results:
        print(f"\n📋 {result['title']}")
        print(f"   Score: {result['score']}/5")
        print(f"   Viabilidade: {result.get('viability', 'N/A')}")
        print(f"   Recomendação: {result.get('recommendation', 'N/A')}")

    evaluator.save_results(results)
