# Faro Fantasma — explicação para apresentação

## O que o projeto faz

É um inventário acadêmico de cibersegurança em Python. O usuário cadastra equipamentos, consulta por ID ou nome, altera responsável e setor, remove registros, associa vulnerabilidades e define dependências. A interface Flask mostra o risco próprio e o risco efetivo de cada equipamento. O menu de terminal original permanece disponível.

## Requisito 1 — orientação a objetos

`models/models.py` contém a classe base `Equipamento`. Cada equipamento do inventário é um objeto individual. As subclasses `Notebook`, `Servidor`, `Roteador` e `SoftwareLicenciado` herdam os dados comuns e definem seus respectivos tipos e fatores de exposição. Esse comportamento específico por subclasse é um exemplo de polimorfismo. A classe `Vulnerabilidade` guarda descrição, severidade e status. Cada vulnerabilidade pertence ao registro de um equipamento; não há um catálogo compartilhado de vulnerabilidades.

**Por que essa decisão?** Mantém os dados e comportamentos organizados por equipamento e permite mostrar herança e polimorfismo com código relativamente simples. O fator é uma ponderação didática autorizada como possibilidade pelo enunciado, não uma medição real de exposição.

## Requisito 2 — dados persistidos como lista JSON

`repository/storage.py` converte os equipamentos para uma lista de objetos JSON e grava o arquivo. Na leitura, reconstrói os objetos e seus vínculos. As vulnerabilidades e dependências ficam dentro de cada equipamento. `inventario.py` reúne as operações de cadastro, busca, edição, remoção e associação.

**Por que JSON?** O formato atende à estrutura pedida no enunciado e é fácil de abrir e estudar. A solução é apropriada para demonstração, mas o arquivo não foi projetado para gravações simultâneas. Rode uma única instância e não use o terminal junto da interface sobre o mesmo arquivo. Ao remover um ativo, o inventário remove referências a ele também no menu de terminal.

## Requisito 3 — contêiner e 24 horas

O `Dockerfile` usa uma imagem Python, instala as dependências declaradas e executa a interface com Gunicorn. Dentro do contêiner a aplicação escuta na porta **5000**. O procedimento do README mapeia a porta **2233 do servidor** para a 5000 do contêiner e guarda o JSON em `dados/` fora dele. O exemplo limita inicialmente o acesso ao próprio servidor; a publicação em outra interface depende da autorização e da configuração da rede.

**Por que um volume?** Se os dados ficassem apenas no sistema de arquivos interno do contêiner, poderiam ser perdidos ao removê-lo. A opção de reinício ajuda a retomá-lo, mas não comprova funcionamento por 24 horas. O contêiner respondeu no ambiente de desenvolvimento anterior, mas o Docker local não estava disponível para repetir o teste e o requisito de 24 horas no servidor continua pendente. Antes de expor o sistema, lembre que ele não tem autenticação nem controle de acesso; use dados de demonstração e rede autorizada.

## Requisito 4 — risco próprio e efetivo

`risco.py` associa notas didáticas às severidades: Baixa = 2, Média = 5, Alta = 8 e Crítica = 10. Não são notas CVSS oficiais. O risco próprio é a soma das notas das vulnerabilidades do equipamento, ponderada pelo fator de exposição do tipo: notebook 1; servidor 1,3; roteador 1,2; software 1,1. Os registros com status Corrigida também entram na soma; o status é apenas informativo.

O enunciado expressa o risco próprio como `b = M v`. Aqui, cada vulnerabilidade fica na lista do equipamento afetado; somar essas notas equivale ao produto para essa representação, sem construir explicitamente uma matriz M separada. O programa monta a matriz de dependências A. Se A depende de B com peso 0,5, A recebe metade do risco efetivo de B. O cálculo resolve `x = b + A x`, isto é, `(I - A)x = b`.

Antes de resolver, o código verifica o número de condição de `I - A`; se o sistema for singular ou estiver próximo da singularidade, exibe um aviso. O NumPy resolve o sistema diretamente com `numpy.linalg.solve`. A tela limita pesos a [0, 1) e exige que a soma em cada linha seja menor que 1, condição suficiente para a invertibilidade nesse modelo.

**Exemplo conferido:** C é notebook e tem uma vulnerabilidade Alta, então seu risco é 8. B depende de C com peso 0,5 e não tem vulnerabilidades: seu risco efetivo é 4. A depende de B com peso 0,25 e também não tem vulnerabilidades: seu risco efetivo é 1.

**Por que NumPy?** Ele fornece operações matriciais e um resolvedor de sistemas, evitando implementar álgebra linear do zero. O cálculo fica separado da interface para facilitar a leitura e os testes.

## O que a interface mostra

A página apresenta o total de ativos, vulnerabilidades e dependências, destaca o maior risco efetivo considerando todo o inventário e exibe riscos e vínculos em cada cartão. Busca, inclusão e formulários enviam pedidos ao Flask em `app.py`. A identidade visual foi inspirada nas referências enviadas; a imagem foi gerada por IA. Há controle de movimento quando a preferência de movimento reduzido do sistema não está ativa.

## Testes e limites

A suíte `python -m unittest discover -s tests -v` passou com 14 testes no ambiente local preparado. Os testes cobrem fluxos principais, dados inválidos, persistência, fatores, severidades, dependências, remoção e matrizes singulares e quase singulares. Um teste de navegador com dados temporários confirmou cadastro, associação de vulnerabilidade e recarga dos dados.

A execução do Docker no servidor da faculdade e uma observação de 24 horas ainda precisam ser verificadas. O enunciado completo do Trabalho 1 não foi localizado, então não se pode garantir que todos os requisitos anteriores foram atendidos. A edição disponível altera responsável e setor, não hostname ou tipo. O arquivo JSON e o aplicativo não foram projetados para acesso concorrente ou uso público em produção. A entrega ao repositório, o acesso da professora e o domínio do código pelo estudante também precisam ser confirmados.

## Como apresentar em cinco minutos

1. Mostre um ativo, sua classe concreta e onde ele é gravado no JSON.
2. Cadastre ou mostre uma vulnerabilidade e explique a escala didática.
3. Mostre uma dependência e calcule à mão um exemplo pequeno.
4. Aponte a verificação de invertibilidade e a solução pelo NumPy em `risco.py`.
5. Explique o Dockerfile, a diferença entre as portas 2233 e 5000, o volume e a pendência das 24 horas.
