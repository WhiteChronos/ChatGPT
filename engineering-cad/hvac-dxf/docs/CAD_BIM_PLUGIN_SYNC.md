# CAD Block DXF / DWF / BIM — source integration

- Source release: 1.1.1 (generic software from 1.1.0, private catalog snapshot updated in 1.1.1).
- Scope: reusable CAD publication, catalog and BIM/OBJ modules, tests and canonical workflow integration. Existing technical-block and isometric skills remain the governing CAD implementation; preserve R9, manufacturer gates and compact names.
- This public tree is a source-only projection, not a backup of the private plugin. No private plugin identifiers, operational index, recovery report, CAD assets, personal author metadata, source documents or private hashes are included.
- Private release and GitHub code are separately versioned. For a release update, compare source modules, stage tests and preserve the private catalog; never synchronize private blobs to GitHub.
- Catalog tests: `python -m unittest discover -s skills/cad-library-memory/tests -v` from engineering-cad/hvac-dxf.
- BIM tests: `python -m unittest discover -s skills/bim-family-engineering/tests -v` with CadQuery and trimesh installed. IFC end-to-end requires an actual IfcOpenShell backend; RFA and DWF need authorized vendor hosts. No production approval from smoke tests alone.
- Catalog root must be an explicit authorized private location outside the public checkout. The empty example index is not an operational catalog.
