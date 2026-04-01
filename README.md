# Add Camadas

Plugin QGIS em Python para baixar arquivos de camadas geoespaciais e adiciona-los ao projeto a partir de um link direto ou de um identificador BDGEx.

## Objetivo

O plugin abre uma interface simples no QGIS para:

- escolher a origem do arquivo (`BDGEx` ou `Link`)
- informar se a camada e `vetor` ou `raster`
- baixar o arquivo
- extrair o conteudo quando vier em `.zip`
- carregar a camada no projeto atual do QGIS

## Estrutura

- `add_camadas/__init__.py`: ponto de entrada reconhecido pelo QGIS
- `add_camadas/add_camadas.py`: integracao do plugin com menu, toolbar e abertura da janela
- `add_camadas/add_camadas_dockwidget.py`: logica principal de download, validacao, extracao e carga da camada
- `add_camadas/add_camadas_dockwidget_base.ui`: interface grafica criada no Qt Designer
- `add_camadas/metadata.txt`: metadados do plugin

## Requisitos

- QGIS 3.x
- Python com as dependencias do ambiente do QGIS
- biblioteca `requests`

## Desenvolvimento

1. Abra o projeto no ambiente Python usado pelo QGIS.
2. Copie a pasta `add_camadas` para o diretorio de plugins do QGIS durante os testes, se necessario.
3. Reinicie o QGIS ou recarregue os plugins apos alteracoes no codigo.

## Observacoes

- O projeto contem arquivos auxiliares de experimento fora da pasta do plugin principal.
- A logica do plugin esta concentrada em `add_camadas/add_camadas_dockwidget.py`.
