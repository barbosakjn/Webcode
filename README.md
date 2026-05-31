# 🏆 USPTO Patent Sourcing - Análise de Viabilidade Comercial

Sistema automatizado para encontrar, analisar e avaliar patentes expiradas do USPTO com potencial comercial.

## 📋 O que faz

1. **Coleta** patentes expiradas do USPTO por categoria (casa, cozinha, pet, ferramentas, jardim)
2. **Filtra** por status de expiração confirmado
3. **Avalia** cada patente com nota 1-5 usando Claude para análise de viabilidade comercial
4. **Gera** relatórios com top oportunidades e insights

## 🚀 Instalação

```bash
pip install -r requirements.txt
```

## 📖 Como usar

### 1. Configurar chave da API Anthropic

```bash
export ANTHROPIC_API_KEY="sua-chave-aqui"
```

### 2. Executar pipeline completo

```bash
python main_pipeline.py
```

Isso vai:
- ✓ Buscar patentes expiradas
- ✓ Filtrar por categorias
- ✓ Avaliar viabilidade (Claude)
- ✓ Gerar relatórios

### 3. Analisar resultados

```bash
python analyze_results.py
```

Gera:
- 📊 Distribuição de scores
- 🏆 Top 10 oportunidades
- 💡 Insights de SAAS
- 📋 Export em CSV

## 📊 Critério de Avaliação (1-5)

| Score | Viabilidade | Descrição |
|-------|-------------|-----------|
| **5** | ⭐⭐⭐⭐⭐ Excelente | Produto simples, consumidor final, demanda clara, custo baixo |
| **4** | ⭐⭐⭐⭐ Muito Bom | Bom mercado, fabricação viável, margem saudável |
| **3** | ⭐⭐⭐ Moderado | Viável, mas nicho específico ou complexidade média |
| **2** | ⭐⭐ Fraco | Especializado, mercado limitado, complexo |
| **1** | ⭐ Não Viável | Muito complexo, sem mercado, custo proibitivo |

## 📁 Estrutura de arquivos

```
.
├── main_pipeline.py          # Pipeline principal
├── patent_collector.py       # Coleta de patentes (USPTO API)
├── patent_evaluator.py       # Avaliador (Claude)
├── analyze_results.py        # Análise de resultados
├── requirements.txt          # Dependências
├── patents_data.json         # Dados brutos coletados
├── evaluations_batch_*.json  # Avaliações por lote
├── final_report.json         # Relatório consolidado
└── patentes_viabilidade.csv  # Exportação para Excel
```

## 🔑 Funcionalidades principais

### PatentCollector
```python
collector = USPTOPatentCollector()
patents = collector.search_expired_patents(['A47B', 'A47C'], limit=100)
```

### PatentEvaluator
```python
evaluator = PatentViabilityEvaluator(batch_size=50)
results = evaluator.process_patents_in_batches(patents)
```

### Análise
```python
analyzer = ResultsAnalyzer()
analyzer.generate_executive_summary()
analyzer.export_csv()
```

## 💡 Casos de Uso

### 1. E-commerce / Dropshipping
- Encontrar produtos com demanda confirmada
- Validar antes de investir em estoque
- Múltiplas fontes = menor risco

### 2. Manufatura/OEM
- Identificar designs maduros
- Reduzir tempo de R&D
- Colocar produto no mercado em semanas

### 3. SAAS (Oportunidade de Negócio)
- API de busca e análise de patentes
- Motor de scoring automático
- Dashboard para pequenas empresas de e-commerce
- Potencial: $99-499/mês × 500k+ usuários

## ⚖️ Considerações Legais

✅ **PERMITIDO**:
- Usar patentes completamente expiradas
- Produzir baseado em patentes públicas
- Vender produtos baseados em patentes expiradas

⚠️ **VERIFICAR**:
- Marcas registradas (não expiram)
- Extensões de patente
- Direitos de design

## 📊 Exemplo de Resultado

```json
{
  "patent_id": "US6789123",
  "title": "Vaso com Sistema de Irrigação Automática",
  "score": 4,
  "viability": "alta",
  "market_demand": "Demanda em crescimento no segmento de jardinagem urbana",
  "estimated_cost": "$2-5 USD",
  "profit_potential": "Vendido a $14-22 no Amazon",
  "recommendation": "Altamente recomendado. Produto simples, mercado validado"
}
```

## 📈 Próximos passos

1. ✓ Executar análise completa
2. ✓ Selecionar top 5-10 patentes
3. ✓ Validar marcas registradas
4. ✓ Consultar advogado de PI
5. ✓ Solicitar cotações no Alibaba
6. ✓ Testar protótipo
7. ✓ Lançar no Amazon/AliExpress

## 🤝 Suporte

- Documenhção USPTO: https://www.uspto.gov/
- API Anthropic: https://docs.anthropic.com/

---

**Desenvolvido para encontrar oportunidades comerciais reais em patentes expiradas.**
