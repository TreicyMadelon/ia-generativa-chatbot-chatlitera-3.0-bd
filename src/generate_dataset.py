# src/generate_dataset.py
"""
Gerador do dataset do ChatLitera 2.0.

Gera data/perguntas-respostas_feiras_literarias.csv com ~1000 pares (pergunta, resposta)
cobrindo os principais temas: datas, locais, enderecos, autores convidados,
autores homenageados, ingressos, programacao e perguntas fora de escopo.

CONVENCAO DE ACENTOS NESTE ARQUIVO:
    user_input (perguntas): sem acentos e em minusculas.
        Razao: simula a forma como usuarios reais digitam,
        aumentando a robustez da busca por similaridade.
        O text-similarity-br normaliza internamente ao comparar.
    response (respostas): com acentuacao correta em portugues brasileiro.
        Razao: o usuario le as respostas; gramatica correta e esperada.

Execute uma unica vez antes de iniciar o chatbot:
    python src/generate_dataset.py
"""

import csv
import os
import random
import unicodedata

random.seed(42)


# ---------------------------------------------------------------------------
# Utilitario: remove acentos para gerar user_inputs sem acentuacao
# ---------------------------------------------------------------------------

def sem_acentos(texto: str) -> str:
    """Remove acentos do texto mantendo o restante intacto."""
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if not unicodedata.combining(c))


# ---------------------------------------------------------------------------
# Dados base: cada feira contem campos acentuados (para respostas)
# e o sigla sem acento (para user_inputs).
# ---------------------------------------------------------------------------

FEIRAS = [
    {
        "nome": "Bienal Internacional do Livro de São Paulo",
        "sigla": "Bienal do Livro SP",
        "local": "São Paulo (SP) - Pavilhão do Anhembi",
        "endereco": "Av. Olavo Fontoura, 1209 - Santana, São Paulo (SP) - CEP 02012-021 (Pavilhão do Anhembi)",
        "mes": "julho",
        "site": "www.bienaldolivro.com.br",
        "descricao": (
            "um dos maiores eventos literários da América Latina, "
            "reunindo editoras, autores e leitores do mundo inteiro"
        ),
        "homenageados": ["Clarice Lispector", "Jorge Amado", "Ariano Suassuna"],
        "convidados_exemplos": [
            "Milton Hatoum", "Djamila Ribeiro", "Itamar Vieira Junior",
            "Ailton Krenak", "Conceição Evaristo",
        ],
    },
    {
        "nome": "Bienal do Livro Rio de Janeiro",
        "sigla": "Bienal Rio",
        "local": "Rio de Janeiro (RJ) - Riocentro",
        "endereco": "Av. Salvador Allende, 6555 - Barra da Tijuca, Rio de Janeiro (RJ) - CEP 22783-127 (Riocentro, Pavilhão 3)",
        "mes": "setembro",
        "site": "www.bienaldorio.com.br",
        "descricao": (
            "um dos eventos mais aguardados do Rio, com lançamentos exclusivos "
            "e encontros com grandes autores brasileiros e internacionais"
        ),
        "homenageados": ["Machado de Assis", "Clarice Lispector", "Graciliano Ramos"],
        "convidados_exemplos": [
            "Conceição Evaristo", "Djamila Ribeiro", "Milton Hatoum",
            "Lygia Fagundes Telles", "Ailton Krenak",
        ],
    },
    {
        "nome": "FLIP - Festa Literária Internacional de Paraty",
        "sigla": "FLIP",
        "local": "Paraty (RJ)",
        "endereco": "Praça da Matriz, s/n - Centro Histórico, Paraty (RJ) - CEP 23970-000",
        "mes": "julho/agosto",
        "site": "www.flip.org.br",
        "descricao": (
            "um festival intimista e sofisticado realizado na histórica cidade de Paraty, "
            "reconhecido internacionalmente pela qualidade de sua programação"
        ),
        "homenageados": [
            "Guimarães Rosa", "Cora Coralina", "Lima Barreto",
            "Hilda Hilst", "Manoel de Barros", "Carlos Drummond de Andrade",
        ],
        "convidados_exemplos": [
            "Conceição Evaristo", "Djamila Ribeiro", "Ailton Krenak",
            "Itamar Vieira Junior", "Milton Hatoum", "Lygia Fagundes Telles",
        ],
    },
    {
        "nome": "FLIC - Festa Literária de Belo Horizonte",
        "sigla": "FLIC",
        "local": "Belo Horizonte (MG)",
        "endereco": "Praça da Liberdade, s/n - Funcionários, Belo Horizonte (MG) - CEP 30140-010 (Circuito Liberdade)",
        "mes": "junho",
        "site": "www.flicbh.com.br",
        "descricao": (
            "um festival mineiro com forte identidade cultural, "
            "promovendo debates, oficinas e lançamentos de livros"
        ),
        "homenageados": ["Carlos Drummond de Andrade", "Guimarães Rosa", "Conceição Evaristo"],
        "convidados_exemplos": [
            "Itamar Vieira Junior", "Djamila Ribeiro", "Ailton Krenak", "Milton Hatoum",
        ],
    },
    {
        "nome": "Festa Literária de Porto Alegre",
        "sigla": "Festa Literaria POA",
        "local": "Porto Alegre (RS)",
        "endereco": "Usina do Gasômetro - Av. Presidente João Goulart, 551 - Centro Histórico, Porto Alegre (RS) - CEP 90010-310",
        "mes": "novembro",
        "site": "festaliterariaportaalegre.com.br",
        "descricao": (
            "um dos principais eventos literários do Sul do Brasil, "
            "com intensa programação de autores regionais e nacionais"
        ),
        "homenageados": ["Érico Veríssimo", "Moacyr Scliar", "Rubem Braga"],
        "convidados_exemplos": [
            "Milton Hatoum", "Conceição Evaristo", "Djamila Ribeiro", "Ailton Krenak",
        ],
    },
    {
        "nome": "Feira do Livro de Porto Alegre",
        "sigla": "Feira do Livro POA",
        "local": "Porto Alegre (RS) - Praça da Alfândega",
        "endereco": "Praça da Alfândega, s/n - Centro Histórico, Porto Alegre (RS) - CEP 90010-150",
        "mes": "outubro/novembro",
        "site": "www.feiradolivro.com.br",
        "descricao": (
            "a mais antiga feira literária do Brasil, realizada ao ar livre "
            "na icônica Praça da Alfândega desde 1955"
        ),
        "homenageados": [
            "Érico Veríssimo", "Moacyr Scliar", "Josué Guimarães", "Lya Luft", "Rubem Alves",
        ],
        "convidados_exemplos": [
            "Conceição Evaristo", "Ailton Krenak", "Djamila Ribeiro",
            "Itamar Vieira Junior", "Milton Hatoum",
        ],
    },
    {
        "nome": "FLOR - Feira Literária do Orgulho e Resistência",
        "sigla": "FLOR",
        "local": "São Paulo (SP)",
        "endereco": "Largo do Arouche, s/n - República, São Paulo (SP) - CEP 01219-010",
        "mes": "junho",
        "site": "www.feiraflor.com.br",
        "descricao": (
            "uma feira literária dedicada a vozes LGBTQIA+, periféricas e de resistência, "
            "celebrando a diversidade e o poder transformador da literatura"
        ),
        "homenageados": ["Caio Fernando Abreu", "Cassandra Rios", "João Silvério Trevisan"],
        "convidados_exemplos": [
            "Djamila Ribeiro", "Ailton Krenak", "Conceição Evaristo", "Itamar Vieira Junior",
        ],
    },
    {
        "nome": "Bienal do Livro Bahia",
        "sigla": "Bienal Bahia",
        "local": "Salvador (BA) - Centro de Convenções",
        "endereco": "Centro de Convenções da Bahia - Av. Antônio Carlos Magalhães, s/n - Stiep, Salvador (BA) - CEP 41770-019",
        "mes": "outubro",
        "site": "www.bienaldolivrobahia.com.br",
        "descricao": (
            "um dos maiores eventos literários do Nordeste, reunindo autores, editoras "
            "e leitores em Salvador com forte identidade cultural baiana"
        ),
        "homenageados": ["Jorge Amado", "Ariano Suassuna", "Conceição Evaristo"],
        "convidados_exemplos": [
            "Itamar Vieira Junior", "Djamila Ribeiro", "Ailton Krenak", "Milton Hatoum",
        ],
    },
    {
        "nome": "Bienal Internacional do Livro de Pernambuco",
        "sigla": "Bienal PE",
        "local": "Recife (PE) - Centro de Convenções",
        "endereco": "Centro de Convenções de Pernambuco - Complexo Viário Via Expressa, s/n - Camaragibe (PE) - CEP 54768-000",
        "mes": "outubro",
        "site": "www.bienaldolivrope.com.br",
        "descricao": (
            "um dos grandes festivais do livro no coração do Nordeste, destacando autores "
            "regionais e internacionais com rica programação cultural"
        ),
        "homenageados": ["Ariano Suassuna", "João Cabral de Melo Neto", "Clarice Lispector"],
        "convidados_exemplos": [
            "Conceição Evaristo", "Itamar Vieira Junior", "Djamila Ribeiro", "Ailton Krenak",
        ],
    },
    {
        "nome": "Feira do Livro da Unesp",
        "sigla": "Feira Unesp",
        "local": "São Paulo (SP) - Campus da Unesp",
        "endereco": "Rua Quirino de Andrade, 215 - Centro, São Paulo (SP) - CEP 01049-010 (Editora Unesp)",
        "mes": "outubro",
        "site": "www.livraria.unesp.br",
        "descricao": (
            "uma feira acadêmica e literária promovida pela Editora Unesp, "
            "com forte presença de títulos universitários, técnicos e de divulgação científica"
        ),
        "homenageados": ["Mário de Andrade", "Paulo Freire", "Florestan Fernandes"],
        "convidados_exemplos": [
            "Ailton Krenak", "Djamila Ribeiro", "Milton Hatoum", "Conceição Evaristo",
        ],
    },
    {
        "nome": "Flipoços - Festa Literária de Poços de Caldas",
        "sigla": "Flipocos",
        "local": "Poços de Caldas (MG)",
        "endereco": "Thermas Antônio Carlos - Av. Francisco Salles, 544 - Centro, Poços de Caldas (MG) - CEP 37701-366",
        "mes": "agosto",
        "site": "www.flipocos.com.br",
        "descricao": (
            "um festival literário encantador na cidade das águas, com programação "
            "intimista e diversificada para leitores de todas as idades"
        ),
        "homenageados": ["Guimarães Rosa", "Lygia Fagundes Telles", "Rubem Braga"],
        "convidados_exemplos": [
            "Milton Hatoum", "Conceição Evaristo", "Djamila Ribeiro", "Itamar Vieira Junior",
        ],
    },
    {
        "nome": "Festival Literário Catarinense",
        "sigla": "Festival Literario SC",
        "local": "Florianópolis (SC)",
        "endereco": "Centro Integrado de Cultura - Av. Irineu Bornhausen, 5600 - Agronômica, Florianópolis (SC) - CEP 88034-100",
        "mes": "setembro",
        "site": "www.festivalliterariosc.com.br",
        "descricao": (
            "um dos principais festivais do Sul do Brasil, celebrando a literatura "
            "catarinense e nacional com debates, lançamentos e oficinas"
        ),
        "homenageados": ["Cruz e Sousa", "Antonieta de Barros", "Salim Miguel"],
        "convidados_exemplos": [
            "Conceição Evaristo", "Ailton Krenak", "Milton Hatoum", "Djamila Ribeiro",
        ],
    },
]

AUTORES = [
    "Machado de Assis", "Clarice Lispector", "Jorge Amado",
    "José de Alencar", "Cora Coralina", "Guimarães Rosa",
    "Graciliano Ramos", "Lygia Fagundes Telles", "Rubem Braga",
    "Ariano Suassuna", "Milton Hatoum", "Conceição Evaristo",
    "Ailton Krenak", "Djamila Ribeiro", "Itamar Vieira Junior",
]

GENEROS = [
    "romance", "poesia", "conto", "cronica", "literatura infantil",
    "ficcao cientifica", "thriller", "nao-ficcao", "biografia", "ensaio",
]


# ---------------------------------------------------------------------------
# Templates estaticos: pares (lista_perguntas, resposta)
# user_inputs sem acentos | responses com portugues correto
# ---------------------------------------------------------------------------

TEMPLATES = [
    (
        [
            "oi", "ola", "oi tudo bem", "ola, tudo bem?", "bom dia", "boa tarde",
            "boa noite", "hey", "salve", "eai", "e ai", "opa",
        ],
        "Olá! Sou o ChatLitera, seu guia sobre feiras literárias brasileiras. "
        "Posso ajudar com datas, locais, programação, ingressos e muito mais. O que você quer saber?",
    ),
    (
        [
            "tchau", "ate logo", "ate mais", "obrigado tchau", "valeu, tchau",
            "foi otimo obrigado", "ate", "xau", "flw", "falou",
        ],
        "Até logo! Espero ter ajudado. Continue participando das feiras literárias do Brasil!",
    ),
    (
        [
            "obrigado", "obrigada", "valeu", "muito obrigado", "thanks",
            "grato", "grata", "agradeco",
        ],
        "Fico feliz em ajudar! Se tiver mais dúvidas sobre feiras literárias, é só perguntar.",
    ),
]


# ---------------------------------------------------------------------------
# Templates dinamicos: expandidos para cada feira.
# user_inputs usam sem_acentos(sigla) e sem_acentos(nome).
# Respostas usam campos acentuados diretamente do dicionario da feira.
# ---------------------------------------------------------------------------

DYNAMIC_TEMPLATES = [
    (
        [
            "quando e a {sigla_raw}?",
            "qual a data da {sigla_raw}?",
            "em que mes acontece a {sigla_raw}?",
            "quando vai ser a {sigla_raw} esse ano?",
            "qual o periodo da {sigla_raw}?",
            "quais as datas da {nome_raw}?",
            "quando ocorre a {nome_raw}?",
        ],
        "A {nome} geralmente acontece em {mes}. "
        "Para as datas exatas desta edição, consulte {site}.",
    ),
    (
        [
            "onde fica a {sigla_raw}?",
            "onde acontece a {sigla_raw}?",
            "qual e o local da {sigla_raw}?",
            "em que cidade e a {sigla_raw}?",
            "onde e realizada a {nome_raw}?",
            "qual a cidade da {sigla_raw}?",
            "a {sigla_raw} e em qual cidade?",
        ],
        "A {nome} é realizada em {local}.",
    ),
    (
        [
            "qual o endereco da {sigla_raw}?",
            "qual o endereco da {nome_raw}?",
            "onde exatamente fica a {sigla_raw}?",
            "me da o endereco da {sigla_raw}",
            "qual o endereco completo da {sigla_raw}?",
            "em que rua fica a {sigla_raw}?",
            "como chegar na {sigla_raw}?",
        ],
        "O endereço da {nome} é: {endereco}. "
        "Para informações de transporte e estacionamento, consulte {site}.",
    ),
    (
        [
            "o que e a {sigla_raw}?",
            "me fale sobre a {sigla_raw}",
            "me conta sobre a {nome_raw}",
            "o que e a {nome_raw}?",
            "me explica o que e a {sigla_raw}",
            "fala sobre a {sigla_raw}",
        ],
        "A {nome} é {descricao}. "
        "Acesse {site} para mais informações.",
    ),
    (
        [
            "quanto custa o ingresso da {sigla_raw}?",
            "qual o preco do ingresso para a {sigla_raw}?",
            "a {sigla_raw} e paga?",
            "precisa pagar para entrar na {sigla_raw}?",
            "tem entrada gratuita na {sigla_raw}?",
            "a {nome_raw} cobra entrada?",
        ],
        "Os preços dos ingressos da {nome} variam a cada edição. "
        "Em geral, há ingressos simbólicos (a partir de R$ 20,00) e costumam existir dias ou atividades de entrada gratuita. "
        "Verifique os valores atuais em {site}.",
    ),
    (
        [
            "qual a programacao da {sigla_raw}?",
            "quais as atividades da {sigla_raw}?",
            "o que tem na {sigla_raw}?",
            "quais eventos tem na {sigla_raw}?",
            "o que acontece na {sigla_raw}?",
            "tem bate-papo com autores na {sigla_raw}?",
            "tem oficinas na {sigla_raw}?",
        ],
        "A {nome} costuma oferecer: bate-papos com autores, mesas de debate, "
        "lançamentos de livros, oficinas literárias e espaços para crianças. "
        "A programação completa é divulgada em {site} próximo ao evento.",
    ),
    (
        [
            "quais autores ja foram convidados para a {sigla_raw}?",
            "quem ja participou da {sigla_raw}?",
            "quais escritores ja estiveram na {sigla_raw}?",
            "quem ja foi convidado para a {sigla_raw}?",
            "quais escritores costumam ir a {sigla_raw}?",
        ],
        "A {nome} já recebeu como convidados nomes como {conv1}, {conv2} e {conv3}, "
        "entre outros autores brasileiros e internacionais. "
        "Os convidados de cada nova edição são anunciados em {site}.",
    ),
    (
        [
            "quem foi homenageado na {sigla_raw}?",
            "quem sao os homenageados da {sigla_raw}?",
            "quais autores foram homenageados na {sigla_raw}?",
            "a {sigla_raw} ja homenageou quais autores?",
            "quem recebeu homenagem na {nome_raw}?",
            "quem e o homenageado da {sigla_raw}?",
        ],
        "A {nome} já prestou homenagem a grandes nomes da literatura, como {hom1}, {hom2} e {hom3}. "
        "O autor ou autora homenageado(a) de cada edição é anunciado(a) em {site}.",
    ),
    (
        [
            "por que a {sigla_raw} e importante?",
            "qual a importancia da {sigla_raw}?",
            "por que devo ir a {sigla_raw}?",
            "vale a pena ir na {sigla_raw}?",
        ],
        "A {nome} é fundamental para fomentar a leitura e a cultura no Brasil, "
        "conectando autores, editoras e leitores de todo o país. "
        "É uma experiência enriquecedora para qualquer amante da literatura.",
    ),
]


# ---------------------------------------------------------------------------
# Perguntas gerais sobre feiras literarias no Brasil
# ---------------------------------------------------------------------------

GENERAL_QA = [
    (
        "quais sao as principais feiras literarias do brasil?",
        "As principais feiras literárias do Brasil são: Bienal Internacional do Livro de SP, "
        "Bienal do Rio, FLIP (Paraty), FLIC (Belo Horizonte), Festa Literária de Porto Alegre, "
        "Feira do Livro de Porto Alegre, FLOR (São Paulo), Bienal Bahia, Bienal PE (Recife), "
        "Feira Unesp, Flipoços (Poços de Caldas) e Festival Literário Catarinense.",
    ),
    (
        "qual a maior feira literaria do brasil?",
        "A Bienal Internacional do Livro de São Paulo é considerada a maior feira literária do Brasil "
        "e uma das maiores da América Latina, recebendo milhões de visitantes por edição.",
    ),
    (
        "qual a mais antiga feira literaria do brasil?",
        "A Feira do Livro de Porto Alegre, realizada desde 1955 na Praça da Alfândega, "
        "é a mais antiga feira literária do Brasil. Uma tradição de mais de 60 anos.",
    ),
    (
        "quais feiras literarias tem atividades para criancas?",
        "A maioria das grandes feiras tem espaços dedicados ao público infantil. "
        "Bienal do Livro SP, Bienal Rio e FLIP costumam ter programação especial para crianças, "
        "com contação de histórias e oficinas criativas.",
    ),
    (
        "posso comprar livros nas feiras literarias?",
        "Sim! As feiras literárias são ótimos locais para comprar livros, geralmente com descontos "
        "e promoções especiais. Muitas editoras oferecem preços diferenciados durante os eventos.",
    ),
    (
        "qual a diferenca entre bienal e feira literaria?",
        "A principal diferença é a frequência: bienal significa que o evento ocorre a cada dois anos, "
        "enquanto feira pode ser anual. No conteúdo, ambas vendem livros e promovem encontros culturais, "
        "mas as bienais costumam ser maiores em escala.",
    ),
    (
        "tem alguma feira literaria em julho?",
        "Sim! Julho é um mês cheio de feiras literárias. A FLIP (Paraty) e a Bienal do Livro SP "
        "costumam ocorrer nessa época. É uma ótima opção para as férias escolares.",
    ),
    (
        "me recomende uma feira para iniciantes em literatura",
        "Para quem está começando, a Bienal Internacional do Livro de São Paulo é excelente: "
        "tem uma enorme variedade de títulos, preços acessíveis e programação para todos os gostos. "
        "A Feira do Livro de Porto Alegre também é muito acolhedora.",
    ),
    (
        "tem feira literaria no nordeste?",
        "Sim! O Nordeste tem eventos literários de peso: a Bienal do Livro Bahia (Salvador) "
        "e a Bienal Internacional do Livro de Pernambuco (Recife) são os maiores.",
    ),
    (
        "as feiras literarias sao apenas para adultos?",
        "Não! As principais feiras têm programação para todas as idades. "
        "Há sessões infantis, juvenis e adultas, tornando-as ótimas opções de passeio em família.",
    ),
    (
        "como me inscrever em uma oficina de feira literaria?",
        "As inscrições para oficinas costumam ser feitas pelo site oficial de cada feira, "
        "geralmente com vagas limitadas. Fique de olho nos sites com antecedência, "
        "pois as oficinas têm alta demanda.",
    ),
]


# ---------------------------------------------------------------------------
# Respostas genericas para perguntas sobre "bienal do livro" sem especificar cidade
# ---------------------------------------------------------------------------

_RESP_BIENAL_GENERICA = (
    "A Bienal do Livro é um grande festival cultural e literário que reúne editoras, "
    "livrarias, autores e leitores para celebrar a leitura. "
    "No Brasil temos várias: Bienal de São Paulo, Bienal do Rio de Janeiro, "
    "Bienal Bahia (Salvador) e Bienal de Pernambuco (Recife). "
    "Sobre qual delas você gostaria de saber mais?"
)

_RESP_BIENAL_DATA_GENERICA = (
    "Temos várias Bienais do Livro no Brasil, cada uma com seu calendário próprio: "
    "São Paulo (julho), Rio de Janeiro (setembro), Bahia (outubro) e Pernambuco (outubro). "
    "Sobre qual delas você quer saber a data exata?"
)

_RESP_BIENAL_LOCAL_GENERICA = (
    "Existem Bienais do Livro em diferentes cidades brasileiras: "
    "São Paulo (Pavilhão do Anhembi - Av. Olavo Fontoura, 1209), "
    "Rio de Janeiro (Riocentro - Av. Salvador Allende, 6555), "
    "Salvador/BA (Centro de Convenções da Bahia) e "
    "Recife/PE (Centro de Convenções de Pernambuco). Qual delas você quer conhecer?"
)

GENERIC_TYPE_QA = [
    ("o que e a bienal do livro?",           _RESP_BIENAL_GENERICA),
    ("o que e bienal do livro?",             _RESP_BIENAL_GENERICA),
    ("me fala sobre a bienal do livro",      _RESP_BIENAL_GENERICA),
    ("o que e a bienal?",                    _RESP_BIENAL_GENERICA),
    ("o que e uma bienal literaria?",        _RESP_BIENAL_GENERICA),
    ("quando e a bienal do livro?",          _RESP_BIENAL_DATA_GENERICA),
    ("qual a data da bienal do livro?",      _RESP_BIENAL_DATA_GENERICA),
    ("onde acontece a bienal do livro?",     _RESP_BIENAL_LOCAL_GENERICA),
    ("onde e a bienal do livro?",            _RESP_BIENAL_LOCAL_GENERICA),
    (
        "o que e um festival literario?",
        "Um festival literário é um evento cultural dedicado à celebração da leitura e da literatura, "
        "reunindo autores, editoras, livreiros e leitores. Costumam incluir debates, lançamentos de livros, "
        "oficinas e atividades culturais. No Brasil se destacam: FLIP (Paraty), FLIC (BH), FLOR (SP), "
        "Flipoços (Poços de Caldas) e Festival Literário Catarinense.",
    ),
    (
        "o que e uma feira literaria?",
        "Uma feira literária é um espaço de encontro entre leitores, autores e editoras "
        "para vender, lançar e debater livros. Podem durar dias ou semanas, com programação "
        "cultural variada. As mais famosas no Brasil: Bienal SP, FLIP, FLIC, FLOR, "
        "Bienal Bahia, Bienal PE e Feira do Livro de Porto Alegre.",
    ),
]

GENRE_QA = [
    (
        f"voce recomenda alguma feira para quem gosta de {genero}?",
        f"Para quem aprecia {genero}, a Bienal do Livro SP costuma ter a maior variedade de títulos "
        f"e lançamentos nesse estilo. A FLIP também tem mesas temáticas e debates sobre diferentes "
        f"correntes literárias. Vale conferir a programação antes de ir.",
    )
    for genero in GENEROS
]

OUT_OF_SCOPE_QA = [
    (
        "qual o resultado do jogo de ontem?",
        "Desculpe, meu foco são as feiras literárias brasileiras! "
        "Posso ajudar com datas, autores, ingressos e programação de eventos literários.",
    ),
    (
        "quanto vale um dolar hoje?",
        "Isso foge do meu domínio! Sou especialista em feiras literárias do Brasil. "
        "Posso ajudar com informações sobre Bienal, FLIP, FLIC e outros eventos.",
    ),
    (
        "me recomende um restaurante",
        "Restaurantes não são a minha especialidade, mas feiras literárias sim! "
        "Que tal saber mais sobre algum evento literário?",
    ),
    (
        "qual o melhor time de futebol do brasil?",
        "Isso é muito controverso e foge do meu domínio! "
        "Mas posso dizer com certeza qual é o melhor evento literário para você visitar. O que acha?",
    ),
]

FUNNEL_QA = [
    (
        "me fala mais sobre feiras literarias",
        "Claro! Sobre qual aspecto você quer saber mais?\n"
        "- Datas e edições\n"
        "- Locais e cidades\n"
        "- Autores participantes\n"
        "- Ingressos e preços\n"
        "- Programação e atividades",
    ),
    (
        "quero informacoes sobre feiras",
        "Posso ajudar! Você quer saber sobre qual feira especificamente? "
        "Temos: Bienal SP, Bienal Rio, FLIP, FLIC, Feira do Livro POA, FLOR, "
        "Bienal Bahia, Bienal PE, Feira Unesp, Flipoços e Festival Literário SC.",
    ),
    (
        "preciso de ajuda",
        "Claro! Sou especialista em feiras literárias brasileiras. "
        "Posso informar sobre datas, locais, programação, ingressos e autores. O que deseja saber?",
    ),
]

# Variacoes coloquiais criticas para Bienal Rio vs Bienal SP
_BIENAL_RIO = next(f for f in FEIRAS if f["sigla"] == "Bienal Rio")
_BIENAL_SP  = next(f for f in FEIRAS if f["sigla"] == "Bienal do Livro SP")

ALIAS_QA = [
    (
        "qual o endereco da bienal do livro do rio?",
        f"O endereço da {_BIENAL_RIO['nome']} é: {_BIENAL_RIO['endereco']}. "
        f"Para informações de transporte e estacionamento, consulte {_BIENAL_RIO['site']}.",
    ),
    (
        "qual o endereco da bienal do livro do rio de janeiro?",
        f"O endereço da {_BIENAL_RIO['nome']} é: {_BIENAL_RIO['endereco']}. "
        f"Para informações de transporte e estacionamento, consulte {_BIENAL_RIO['site']}.",
    ),
    (
        "onde fica a bienal do livro do rio?",
        f"A {_BIENAL_RIO['nome']} é realizada em {_BIENAL_RIO['local']}. "
        f"Endereço completo: {_BIENAL_RIO['endereco']}.",
    ),
    (
        "onde fica a bienal do livro do rio de janeiro?",
        f"A {_BIENAL_RIO['nome']} é realizada em {_BIENAL_RIO['local']}. "
        f"Endereço completo: {_BIENAL_RIO['endereco']}.",
    ),
    (
        "onde e a bienal do rio de janeiro?",
        f"A {_BIENAL_RIO['nome']} acontece em {_BIENAL_RIO['local']} ({_BIENAL_RIO['endereco']}).",
    ),
    (
        "quando e a bienal do livro do rio?",
        f"A {_BIENAL_RIO['nome']} geralmente acontece em {_BIENAL_RIO['mes']}. "
        f"Consulte {_BIENAL_RIO['site']} para as datas exatas.",
    ),
    (
        "onde fica a bienal do livro de sao paulo?",
        f"A {_BIENAL_SP['nome']} acontece em {_BIENAL_SP['local']}. "
        f"Endereço: {_BIENAL_SP['endereco']}.",
    ),
    (
        "qual o endereco da bienal do livro de sao paulo?",
        f"O endereço da {_BIENAL_SP['nome']} é: {_BIENAL_SP['endereco']}. "
        f"Para informações de transporte e estacionamento, consulte {_BIENAL_SP['site']}.",
    ),
    (
        "quando e a bienal do livro de sao paulo?",
        f"A {_BIENAL_SP['nome']} geralmente acontece em {_BIENAL_SP['mes']}. "
        f"Consulte {_BIENAL_SP['site']} para as datas exatas.",
    ),
]


# ---------------------------------------------------------------------------
# Geracao do CSV
# ---------------------------------------------------------------------------

def gerar_linhas() -> list:
    """
    Compila todas as listas em uma unica lista de pares (user_input, response).

    Convencao:
        - user_input: sem acentos, minusculas (simula digitacao real do usuario)
        - response:   com acentuacao correta em portugues brasileiro
    """
    linhas = []

    # 1. Templates estaticos (saudacoes, despedidas, agradecimentos)
    for inputs, response in TEMPLATES:
        for user_input in inputs:
            # Templates estaticos ja estao sem acento nas perguntas
            linhas.append((user_input.lower(), response))

    # 2. Templates dinamicos expandidos por feira
    for feira in FEIRAS:
        sigla_raw = sem_acentos(feira["sigla"]).lower()
        nome_raw  = sem_acentos(feira["nome"]).lower()

        for templates_input, template_resp in DYNAMIC_TEMPLATES:
            for tpl in templates_input:
                # user_input: sem acentos (usa sigla_raw e nome_raw)
                user_input = tpl.format(sigla_raw=sigla_raw, nome_raw=nome_raw)

                # Sorteia homenageados e convidados para variar o dataset
                hom  = random.sample(feira["homenageados"],        min(3, len(feira["homenageados"])))
                conv = random.sample(feira["convidados_exemplos"], min(3, len(feira["convidados_exemplos"])))

                # response: com acentuacao correta (usa campos originais da feira)
                response = template_resp.format(
                    nome=feira["nome"],
                    sigla=feira["sigla"],
                    local=feira["local"],
                    endereco=feira["endereco"],
                    mes=feira["mes"],
                    site=feira["site"],
                    descricao=feira["descricao"],
                    hom1=hom[0],
                    hom2=hom[1] if len(hom) > 1 else hom[0],
                    hom3=hom[2] if len(hom) > 2 else hom[0],
                    conv1=conv[0],
                    conv2=conv[1] if len(conv) > 1 else conv[0],
                    conv3=conv[2] if len(conv) > 2 else conv[0],
                )
                linhas.append((user_input, response))

    # 3. Perguntas gerais
    linhas.extend(GENERAL_QA)

    # 4. Perguntas genericas sem especificar feira
    linhas.extend(GENERIC_TYPE_QA)

    # 5. Recomendacoes por genero
    linhas.extend(GENRE_QA)

    # 6. Fora de escopo
    linhas.extend(OUT_OF_SCOPE_QA)

    # 7. Afunilamento
    linhas.extend(FUNNEL_QA)

    # 8. Aliases de variacoes coloquiais criticas
    linhas.extend(ALIAS_QA)

    return linhas


def gerar_dataset(output_path: str = "data/perguntas-respostas_feiras_literarias.csv", n_target: int = 1000):
    """
    Gera o arquivo CSV com os pares (user_input, response).

    Args:
        output_path: caminho de saida do CSV
        n_target:    numero minimo de linhas desejado. Completa com variacoes
                     aleatorias se necessario.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    linhas = gerar_linhas()

    # Complementa com variacoes aleatorias se abaixo do minimo
    while len(linhas) < n_target:
        feira = random.choice(FEIRAS)
        sigla_raw = sem_acentos(feira["sigla"]).lower()
        conv = random.sample(feira["convidados_exemplos"], min(2, len(feira["convidados_exemplos"])))

        variacao = random.choice([
            (
                f"tem como me informar sobre a {sigla_raw}?",
                f"Claro! A {feira['nome']} acontece em {feira['mes']}, em {feira['local']}. "
                f"Para mais detalhes, acesse {feira['site']}.",
            ),
            (
                f"quero saber tudo sobre a {sigla_raw}",
                f"A {feira['nome']} é {feira['descricao']}. "
                f"Ocorre em {feira['mes']} em {feira['local']}. "
                f"Mais informações em {feira['site']}.",
            ),
            (
                f"vale a pena ir na {sigla_raw}?",
                f"Com certeza! A {feira['nome']} é {feira['descricao']}. "
                f"Confira a programação em {feira['site']} e planeje sua visita.",
            ),
            (
                f"qual o endereco da {sigla_raw}?",
                f"A {feira['nome']} acontece em: {feira['endereco']}. "
                f"Mais detalhes logísticos em {feira['site']}.",
            ),
            (
                f"quais autores ja foram convidados para a {sigla_raw}?",
                f"A {feira['nome']} já recebeu como convidados nomes como {conv[0]} e {conv[1]}, "
                f"entre outros autores. Os convidados de cada nova edição são anunciados em {feira['site']}.",
            ),
        ])
        linhas.append(variacao)

    # Embaralha para distribuir os tipos uniformemente no CSV
    random.shuffle(linhas)

    # Salva em UTF-8 para preservar acentos nas respostas
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["user_input", "response"])
        writer.writerows(linhas)

    print(f"Dataset gerado com {len(linhas)} linhas em '{output_path}'.")


if __name__ == "__main__":
    gerar_dataset()
