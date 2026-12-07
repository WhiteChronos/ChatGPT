# Workflow BIM e OBJ

## Entrada e formatos
- CAD nativo oficial > STEP/BREP oficial > reconstruir de desenho cotado > referencia pendente. Uma identidade, variante e revisao, um mestre 3D. DXF e DWF sao derivados 2D e nao substituem solidos.
- OBJ: malha triangulada, unidades convencionadas por metadata, sem semantica BIM nativa. Preservar eixos, tolerancia, grupos por solido, dimensoes, origem e hash. Cor/material apenas com evidencia; exportador inicial nao cria MTL. Nao aplicar fator 1.2247 do ISO 2D.
- IFC4: objeto semantico com classe justificada, unidade SI, geometria e propriedades. Adaptador IfcOpenShell usa triangulacao e propriedades de fabricante; nao cria automaticamente IfcTypeProduct ou conexoes MEP. Verificar esquema/geom/releitura, importar em visualizador e conferir propriedades e classificacao antes de aprovar. Host IfcOpenShell ausente nesta release; adaptador nao validado ponta a ponta.
- RFA: categoria adequada e RFT em Revit autorizado. NewFamilyDocument, solidos adequados/FreeFormElement quando aplicavel, FamilyManager para parametros e tipos, conectores conforme documentacao, SaveAs. Testar LoadFamily num projeto descartavel da versao alvo. A geometria importada pode nao ser parametricamente editavel; nao prometer isso sem teste. Nenhum exporter Revit incluido nesta release.

## Requisitos por objeto
- fabricante, modelo, variante, revisao, categoria, fonte e SHA-256, unidade, dimensoes documentadas, ponto de insercao, orientacao, parametros, portas/conectores (tipo, tamanho, posicao, orientacao, evidencia), classificacao, finalidade e limites de LOIN/LOD. Desconhecido = pendente. Nenhum LOD certificado por contagem de triangulos.
- Nomes compactos e indices conforme CAD; salvar o mesmo ID no DataCenter e nova revisao quando adicionar formatos. Nao alterar mestre por conversao; manter QA por formato e hash.

## Referencias tecnicas oficiais e repositorios
- IfcOpenShell / Bonsai: https://github.com/IfcOpenShell/IfcOpenShell ; https://docs.ifcopenshell.org/ifcopenshell-python/geometry_creation.html ; https://docs.ifcopenshell.org/autoapi/ifcopenshell/api/geometry/add_mesh_representation/index.html
- IFC: https://technical.buildingsmart.org/standards/ifc/
- Autodesk Revit API: https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API-MainReference/files/html/bc292c96-bc2b-04ab-726b-575d92be61fd.htm ; https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API-MainReference/files/html/a8aa4123-03a0-14c7-f4e5-7bc5a076aa8d.htm ; https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API-MainReference/files/html/67277d5a-0ddf-b617-c9c9-911ecb928af9.htm
- CadQuery: https://github.com/CadQuery/cadquery ; trimesh: https://github.com/mikedh/trimesh ; FreeCAD: https://github.com/FreeCAD/FreeCAD ; Blender: https://github.com/blender/blender
- Dependencias externas: nao instalar automaticamente; verificar versao/licenca/host antes de adotar. Repositorios sao referencias, nao plugins instalados.
