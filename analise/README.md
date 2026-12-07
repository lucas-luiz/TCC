# Script de análise da base de atendimentos do Hospital das Clínicas de Itajubá (HCI)

Foi feita um levantamento de indicadores necessários para entender o perfil dos atendimentos do hospital. Os dados foram utilizados no artigo do trabalho para descrever a base. 

Os dados reunidos são:

- total de atendimentos, período e número de campos      
- % de residentes em Itajubá e municípios vizinhos        
- % de atendimentos pelo SUS                              
- divisão por tipo de atendimento                    
- atendimentos do pronto-socorro em 2024 e 2025           
- % do pronto-socorro de residentes em Itajubá            
- média e mediana de permanência das internações          
- % de atendimentos sem CID principal        

Uso:
    python analise_perfil_hci.py
    python analise_perfil_hci.py --uri {MONGO_URI} --db {DATABASE} --colecao {COLLECTION}