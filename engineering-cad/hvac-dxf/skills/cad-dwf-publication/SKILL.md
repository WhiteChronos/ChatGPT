---
name: cad-dwf-publication
description: Coordenar criacao de blocos tecnicos reais de automacao, instrumentacao, eletrica e HVAC em DXF e publicacao DWF. Usar ao solicitar bloco CAD, modelo de fabricante, biblioteca de blocos ou exportacao DWF/DWFx.
---
# CAD Block DXF / DWF
1. Identifique fabricante, modelo e variante na ficha oficial. Aceite distribuidor somente se autorizado pela marca e comprovado. Foto isolada nao confirma modelo. Preserve fontes e SHA-256.
2. Use as skills irmas technical-block-engineering e isometric-dxf-engineering. Priorize CAD nativo; reconstrucao de ficha deve declarar lacunas e nao servir para fabricacao sem validacao. Nao invente cotas.
3. Gere vistas FRT, ESQ, DIR, SUP, INF, ISO e MV do mesmo STEP/BREP, em metros, Model Space 1:1, Arial. Preserve montagem opaca, curvas continuas e oclusao por faces. ISO limpo sem hidden lines, eixos de desenho 30/90/150, escala true-length uniforme. Compare visualmente com a fonte e com uma vista solida; QA estrutural sozinho nao aprova geometria.
4. Use nomes curtos TIPO_FAB_MODELO_VISTA_REV.dxf (meta 64, maximo 80 caracteres); pastas curtas. Mantenha descricao completa e mapeamento de nomes no INDICE_DXF.csv/TXT. Simbologia separada, apenas com evidencia do projeto.
5. Antes de entregar, audite unidades, dimensoes, sobreposicao, continuidade, fontes, nomes, integridade e conteudo do ZIP. Preserve originais. Nao anuncie aprovacao se houver pendencias.
6. DWF e formato de publicacao, nao substitui DXF editavel. Siga references/WORKFLOW.md. Use AutoCAD/DWG TrueView DWF6 ePlot.pc3 em host autorizado, se disponivel. Sem exportador real, declare DWF BLOQUEADO e entregue DXF valido com instrucoes de publicacao. Nunca altere apenas a extensao. Execute scripts/check_dwf.py sobre a saida DWF6 e abra em visualizador real antes de declarar aprovado. Nao confunda verificacao estrutural com visual.
7. Registre revisao, defeito, causa, fix e regressao. Nao publique arquivos privados nem faca merge/deploy sem autorizacao.

## Biblioteca e BIM
Antes de elaborar, consultar a skill cad-library-memory; apos QA registrar todos os artefatos efetivos e confirmar persistencia na release privada. Para IFC/OBJ/RFA, encaminhar a bim-family-engineering. O fator isometrico de desenho 2D nunca se aplica ao modelo 3D. Sem backend, bloquear formato correspondente.
