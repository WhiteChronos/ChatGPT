# Workflow de DataCenter

## Operacao
1. Consultar index.json e confirmar ID fabricante/modelo/variante. Se historico pendente, recuperar arquivo original primeiro. Nao copiar outro modelo por proximidade.
2. Se a revisao e adequada e seus hashes conferem, restaurar os arquivos. Caso contrario, gerar uma nova revisao e validar com as skills CAD/BIM.
3. Copiar apenas arquivos autorizados para uma pasta temporaria curta. Registrar com metadata explicita: id, revision, manufacturer, model, description, source_class, qa_status, sources, qa_evidence quando aprovado. Campos adicionais: categoria, origem, variante, predecessor, tags, dimensoes, unidade e formatos.
4. `python scripts/catalog.py --root <datacenter> register --metadata <metadata.json> <arquivos...>` calcula os hashes, recusa arquivos vazios, nomes inseguros, duplicatas e sobrescrita de revisao. Verificacao de hash NAO valida semantica do CAD; QA dedicado continua obrigatorio.
5. `verify` confere integridade; `find` pesquisa registros realmente armazenados; `restore ID REV pasta` recupera copias sem sobrescrever. Historico pendente fica separado.
6. Atualizar memoria tecnica, nao transcricao. Publicar snapshot apenas no plugin privado do usuario com update guardado por release; obter nova release e conferir index.json. Nenhuma escrita autonoma/agenda. O diretorio de uma skill instalada pode ser somente leitura e o sandbox e temporario.
7. Se nao houver acesso ao editor do plugin, salvar snapshot ZIP com index.json/blobs e reportar PERSISTENCIA_PENDENTE. Nao usar repositorio publico para dados privados. Nao fazer merge, deploy ou provisionamento sem autorizacao.

## Backup e recuperacao
Cada release privada preserva um snapshot; registrar release ID apos verificar. Ao atualizar, usar release esperada, conferir integridade e evitar perda de registros de outros chats. Se houver conflito, reler indice remoto, mesclar somente revisoes diferentes, testar, atualizar. Para restaurar release antiga, obter arquivo e verificar hash; nao sobrescrever a atual automaticamente.

## Gates
- ID/revisao e hashes presentes e verificados; nenhum arquivo vazio; mesma revisao nao pode alterar conteudo.
- Nenhuma aprovacao de engenharia sem fonte oficial e QA tecnico. O catalogo verifica presenca de evidencia declarada, nao certifica a evidencia.
- Somente artefatos permitidos e explicitamente associados ao bloco. Sem credenciais, dados pessoais ou documentos irrelevantes.
