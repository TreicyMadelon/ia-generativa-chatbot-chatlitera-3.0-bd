# ChatLitera 3.0

Chatbot especializado em feiras literarias brasileiras.
Roda 100% localmente, sem conexao com APIs externas.

## Descrição

O **ChatLitera** é um chatbot que responde perguntas sobre as principais feiras literárias do Brasil — como datas, locais, programação, ingressos e autores participantes — usando apenas dos arquivos CSV e text-similarity-br 0.8.1.

---

## Feiras Cobertas

| Feira | Cidade | Período |
|-------|--------|---------|
| Bienal Internacional do Livro de SP | São Paulo (SP) | Julho |
| Bienal do Rio de Janeiro | Rio de Janeiro (RJ) | Setembro |
| FLIP – Festa Literária Internacional de Paraty | Paraty (RJ) | Julho/Agosto |
| FLIC – Festa Literária de Belo Horizonte | Belo Horizonte (MG) | Junho |
| Festa Literária de Porto Alegre | Porto Alegre (RS) | Novembro |
| Feira do Livro de Porto Alegre | Porto Alegre (RS) | Out./Nov. |
| FLOR – Feira Literária do Orgulho e Resistência | São Paulo (SP) | Junho |
| Bienal do Livro Bahia | Salvador (BA) | Outubro |
| Bienal Internacional do Livro de Pernambuco | Recife (PE) | Outubro |
| Feira do Livro da Unesp | São Paulo (SP) | Outubro |
| Flipoços – Festa Literária de Poços de Caldas | Poços de Caldas (MG) | Agosto |
| Festival Literário Catarinense | Florianópolis (SC) | Setembro |

---

## Medidas de Similaridade e Combinacao de Modelos

O ChatLitera 3.0 utiliza uma abordagem hibrida em dois niveis:

### Nivel 1 - Banco de Dados Estruturado (Pandas)

Antes de qualquer calculo de similaridade, o chatbot consulta o banco
de dados estruturado (feiras_festivais_literarios.csv) usando a funcao
SELECT implementada em src/database.py.

A medida de similaridade usada aqui e a INTERSECCAO DE CONJUNTOS:
    score = |palavras_da_query INTERSECCAO palavras_do_registro|

- Remove stopwords de ambos os lados antes de comparar
- Retorna resultado apenas quando um unico registro tem o maior score
  (evita respostas ambiguas como "bienal" que corresponderia a 4 eventos)
- Dados do periodo 2020-2026

### Nivel 2 - Dataset de Similaridade (text-similarity-br)

Quando o banco de dados nao encontra match unico, o chatbot usa o
text-similarity-br com Comparator.smart(), que combina quatro medidas:

    Medida            | O que avalia
    ------------------|-------------------------------------------
    Cosseno (TF-IDF)  | Frequencia e raridade das palavras
    Levenshtein       | Distancia de edicao (captura typos)
    Fonetica PT-BR    | Sons equivalentes ("caza" = "casa")
    Entidades         | Valores monetarios, datas, modelos

O score final e uma fusao ponderada das quatro medidas.
Threshold minimo: 0.40 (escala 0.0 a 1.0).

### Convencao de Acentos no Dataset

    Coluna user_input: sem acentos e em minusculas
        Razao: simula a digitacao real dos usuarios, aumentando robustez.
        O text-similarity-br normaliza internamente ao comparar.

    Coluna response: com acentuacao correta em portugues brasileiro
        Razao: o usuario le as respostas; gramatica correta e esperada.

---

## Estrutura do Projeto

    chatbot-chatlitera-bd/
        main.py                         ponto de entrada do chatbot
        requirements.txt                dependencias
        .gitignore
        data/
            feiras_literarias.csv       dataset Q&A com 1000 pares (gerado)
            feiras_festivais_literarios.csv  banco de dados estruturado (2020-2026)
        src/
            __init__.py
            generate_dataset.py         gera feiras_literarias.csv
            preprocess.py               aliases criticos de dominio
            vectorizer.py               text-similarity-br Comparator
            chatbot.py                  logica principal (DB + similaridade)
            database.py                 acesso ao banco de dados via pandas

## Dois Arquivos CSV

    feiras_literarias.csv
        Funcao: dataset de perguntas e respostas para busca por similaridade
        Linhas: ~1000 pares (user_input, response)
        Gerado por: python src/generate_dataset.py
        Usado por: src/vectorizer.py (text-similarity-br)

    feiras_festivais_literarios.csv
        Funcao: banco de dados estruturado com informacoes atualizadas
        Linhas: 12 registros de feiras (periodo 2020-2026)
        Colunas: nome_oficial, cidade_estado, organizador, periodicidade,
                 local_de_realizacao, politica_de_ingressos,
                 publico_alvo_ou_tematica, fonte
        Usado por: src/database.py (pandas + funcao select())

## Instalacao e Uso

    pip install -r requirements.txt
    python main.py

Na primeira execucao o modelo text-similarity-br pode demorar alguns
segundos para carregar. Das proximas vezes sera instantaneo.

## Exemplo de Conversa

    ChatLitera: Bem-vindo! Sou o ChatLitera, seu guia sobre feiras literarias.

    Voce: onde fica a flip?
    ChatLitera: Com base nas informacoes mais recentes (periodo 2020-2026),
                Local de realizacao: Centro Historico de Paraty
                Cidade/Estado: Paraty / RJ
                Organizador: Associacao Casa Azul
                ...

    ChatLitera: Voce deseja alguma nova informacao? Para uma nova pergunta,
                envie sua duvida. Caso nao, envie 'nao'.

    Voce: nao
    ChatLitera: Tudo bem! Espero ter ajudado. Ate logo!

## Seguranca

- Nenhuma informacao do usuario e enviada a servicos externos
- O modelo roda inteiramente offline apos instalacao
- Nao ha armazenamento de historico de conversas
- Palavras-chave fora do dominio literario sao filtradas antes da vetorizacao
