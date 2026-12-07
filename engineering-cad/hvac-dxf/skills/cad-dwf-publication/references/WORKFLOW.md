# Workflow CAD
Identidade -> fabricante oficial -> ficha/CAD -> STEP/BREP -> vistas DXF -> QA visual/dimensional -> nomes curtos e indice -> DWF opcional -> QA de publicacao -> ZIP.
## DWF6
Abra o DXF aprovado em AutoCAD ou DWG TrueView em ambiente autorizado. Use PLOT, DWF6 ePlot.pc3, selecione janela/layout e escala de publicacao; confira a previa. Salve .dwf em pasta curta. Para multiplas folhas use PUBLISH. Abra em Autodesk Design Review, compare vistas, camadas, fontes e escala de folha. Registre ferramenta, versao, fonte DXF e SHA-256 da saida. DWFx usa driver diferente; este workflow inicial valida DWF6, nao DWFx nem 3D DWF.
Fonte: https://help.autodesk.com/cloudhelp/2025/ENU/DWGTrueView/files/GUID-A678CB32-484D-4718-A5A9-427D9949636D.htm
## Gates
Identidade incompleta ou fonte insuficiente: referencia/pendente; nao liberar fabricacao. DXF com auditoria falha: bloquear entrega final. Exportador ausente: DWF bloqueado. DWF sem inspeccao visual: pendente. Nenhum arquivo de projeto privado sai do ambiente sem autorizacao.
## Ferramentas
https://github.com/FreeCAD/FreeCAD
https://github.com/CadQuery/cadquery
https://github.com/Open-Cascade-SAS/OCCT
https://github.com/mozman/ezdxf
https://github.com/Kitware/VTK
https://github.com/kevancress/MeasureIt_ARCH

## Extensao v1.1 - DataCenter e BIM
Consultar biblioteca -> recuperar ou elaborar -> QA por formato -> registrar revisao no DataCenter -> conferir hashes -> salvar release privada autorizada. Para OBJ/IFC/RFA usar bim-family-engineering; preservar STEP mestre, nomes curtos e identidade. RFA exige Revit, IFC exige backend e verificacao de schema/geometria; OBJ e malha com unidade convencionada. Ler a memoria e workflow de cad-library-memory.
