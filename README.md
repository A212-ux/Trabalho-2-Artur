# Faro Fantasma — inventário de cibersegurança

Faro Fantasma é a interface Flask para o inventário original. A apresentação visual foi inspirada em cores, insígnias e disciplina militar; é um projeto acadêmico, sem vínculo oficial com o Exército Brasileiro. O menu original em `main.py` continua disponível.

Na página inicial, o destaque de maior risco efetivo é calculado sobre todo o inventário, mesmo durante uma busca. O visual usa uma imagem gerada por IA inspirada nas referências fornecidas e oferece controle de movimento, respeitando a configuração de acessibilidade do sistema.

## Executar no computador

É necessário Python 3.10 ou mais recente. No terminal, dentro da pasta do projeto:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Abra http://localhost:5000. Para usar o programa original no terminal, execute `python main.py`. A interface lê e grava o mesmo `ativos_db.json`. Evite executar simultaneamente o terminal e a interface: o armazenamento em JSON não foi projetado para escritas simultâneas.

## Docker e porta 2233 no servidor

A aplicação escuta na porta 5000 **dentro do contêiner**; a porta do servidor é 2233. Os comandos abaixo são para Linux e iniciam acesso somente no próprio servidor. Verifique antes se a porta está livre e preserve qualquer instalação existente:

```bash
ss -ltn 'sport = :2233'
docker ps -a --filter name=faro-fantasma
```

Na pasta deste projeto, monte a imagem e crie uma pasta para os dados:

```bash
docker build -t faro-fantasma .
mkdir -p dados
```

Para iniciar com o inventário distribuído no pacote, copie `ativos_db.json` para `dados/` **somente se não houver arquivo de dados existente**. Sem essa cópia o inventário começa vazio. Não sobrescreva um inventário que deseja preservar.

Em seguida, gere uma chave local para as mensagens de sessão e inicie uma única instância:

```bash
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
docker run -d --name faro-fantasma --restart unless-stopped \
  -p 127.0.0.1:2233:5000 -e SECRET_KEY \
  -v "$(pwd)/dados:/dados" faro-fantasma
curl -i http://127.0.0.1:2233/
```

Para acessar de outro computador, confirme com o responsável o endereço da interface e a regra de rede. Caso seja autorizado expor nessa interface, substitua `127.0.0.1` pelo IP correto no mapeamento de porta antes de criar o contêiner. O aplicativo é uma demonstração acadêmica e **não tem autenticação nem controle de acesso**: limite o acesso à rede autorizada, use dados de teste e não o exponha diretamente à internet.

O volume preserva o JSON após a remoção do contêiner; faça cópias de segurança. O Dockerfile usa um processo e uma thread, pois o JSON não suporta escritas simultâneas seguras. Não execute o menu de terminal ou uma segunda instância gravando no mesmo arquivo ao mesmo tempo. Para parar e voltar a iniciar, use `docker stop faro-fantasma` e `docker start faro-fantasma`. O reinício automático e a resposta ao `curl` não comprovam as 24 horas: essa verificação precisa ocorrer no servidor.

## Operações e cálculo

Cadastre ativos com ID único, busque por ID ou parte do nome, edite responsável e setor, remova ativos e associe vulnerabilidades. No cartão de cada ativo, também é possível adicionar ou remover dependências. Ao remover um ativo pela interface ou pelo terminal, as referências a ele são retiradas dos demais.

O código original usa severidades textuais, então a interface adota uma **escala didática**, não oficial de CVSS: Baixa = 2, Média = 5, Alta = 8 e Crítica = 10. Todos os registros de vulnerabilidade contam, inclusive os com status Corrigida; o status é informativo. Cada risco próprio é a soma das notas multiplicada pelo fator de exposição da classe (notebook 1, servidor 1,3, roteador 1,2, software 1,1). Isso corresponde à soma de M × v, com ponderação opcional por tipo descrita no enunciado.

Uma dependência de A em B com peso 0,5 indica que A recebe metade do risco efetivo de B. Assim, `x = b + A x`, ou `(I - A)x = b`. O cadastro limita cada peso ao intervalo [0, 1) e a soma dos pesos de cada ativo a menos de 1. Antes de resolver com `numpy.linalg.solve`, o programa verifica o número de condição de `I - A`; sistemas singulares ou próximos da singularidade geram aviso. Por exemplo, se B tem risco próprio 8 e A tem risco próprio 0 e depende de B com peso 0,5, os riscos efetivos são 8 e 4, respectivamente.

## Organização e testes

- `models/models.py`: classes dos equipamentos e vulnerabilidades originais.
- `inventario.py` e `repository/storage.py`: operações e persistência originais.
- `app.py`: rotas e validações dos formulários.
- `risco.py`: montagem e resolução do sistema linear.
- `templates/` e `static/`: estrutura e aparência da interface.
- `Dockerfile` e `requirements.txt`: execução no contêiner e dependências.

Execute `python -m unittest discover -s tests -v` com o ambiente virtual ativo. Os testes usam arquivos temporários, sem alterar o inventário original. Antes da apresentação, revise o código e teste pessoalmente cada recurso: o enunciado exige que o estudante compreenda e explique a própria solução.
