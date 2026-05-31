import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time

class USPTOPatentCollector:
    """Coleta patentes expiradas do USPTO via API pública"""

    def __init__(self):
        self.base_url = "https://developer.uspto.gov/ibd-api/v1/search"
        self.categories = {
            'casa': ['A47B', 'A47C', 'A47D', 'A47F', 'A47G', 'A47H', 'A47J'],
            'cozinha': ['A47J', 'F24C', 'F25B', 'A47G'],
            'pet': ['A01K', 'A01M'],
            'ferramentas': ['B25B', 'B25D', 'B25F', 'B25G', 'B25H'],
            'jardim': ['A01B', 'A01C', 'A01D', 'A01G', 'A01M']
        }

    def search_expired_patents(self, category_codes: List[str], limit: int = 100) -> List[Dict]:
        """
        Busca patentes expiradas por código IPC/CPC

        Args:
            category_codes: Lista de códigos IPC/CPC (ex: ['A47B', 'A47C'])
            limit: Limite de resultados

        Returns:
            Lista de patentes com dados básicos
        """
        patents = []

        for code in category_codes:
            try:
                # Query para patentes expiradas (granted e com status EXPIRED)
                query = f"ICL=({code}) AND EXP=EXPIRED"

                params = {
                    'q': query,
                    'rows': limit,
                    'start': 0
                }

                headers = {'Accept': 'application/json'}

                print(f"Buscando categoria {code}...")
                response = requests.get(
                    self.base_url,
                    params=params,
                    headers=headers,
                    timeout=10
                )

                if response.status_code == 200:
                    data = response.json()
                    if 'results' in data:
                        for patent in data['results']:
                            patents.append({
                                'patent_id': patent.get('patent_number', ''),
                                'title': patent.get('patent_title', ''),
                                'abstract': patent.get('abstract', ''),
                                'filing_date': patent.get('filing_date', ''),
                                'grant_date': patent.get('grant_date', ''),
                                'expiration_date': patent.get('expiration_date', ''),
                                'ipc_code': code,
                                'assignee': patent.get('assignee', ''),
                                'inventors': patent.get('inventors', [])
                            })
                            time.sleep(0.1)  # Rate limiting

                print(f"✓ {code}: {len(patents)} patentes encontradas")

            except Exception as e:
                print(f"✗ Erro ao buscar {code}: {str(e)}")
                continue

        return patents

    def get_patent_details(self, patent_number: str) -> Optional[Dict]:
        """Busca detalhes completos de uma patente específica"""
        try:
            # URL do USPTO para dados estruturados
            url = f"https://www.uspto.gov/cgi-bin/json/patent/{patent_number}"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Erro ao buscar detalhes de {patent_number}: {str(e)}")

        return None

    def filter_by_categories(self, patents: List[Dict], categories: List[str]) -> List[Dict]:
        """Filtra patentes por categorias específicas"""
        category_codes = []
        for cat in categories:
            if cat in self.categories:
                category_codes.extend(self.categories[cat])

        return [p for p in patents if p['ipc_code'] in category_codes]

    def save_patents(self, patents: List[Dict], filename: str = 'patents_data.json'):
        """Salva patentes em arquivo JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(patents, f, ensure_ascii=False, indent=2)
        print(f"✓ {len(patents)} patentes salvas em {filename}")


if __name__ == "__main__":
    collector = USPTOPatentCollector()

    # Busca patentes expiradas nas categorias prioritárias
    categories_to_search = ['casa', 'cozinha', 'pet', 'ferramentas', 'jardim']
    all_codes = []

    for cat in categories_to_search:
        all_codes.extend(collector.categories[cat])

    print("Iniciando coleta de patentes expiradas...")
    patents = collector.search_expired_patents(all_codes[:5], limit=50)  # Limite inicial

    if patents:
        collector.save_patents(patents)
        print(f"\nTotal de {len(patents)} patentes coletadas")
    else:
        print("Nenhuma patente encontrada")
