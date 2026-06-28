# src/database.py
"""
Modulo de acesso ao banco de dados de feiras literarias brasileiras.

Trata o arquivo banco-de-dados_feiras_festivais_literarios.csv como um
banco de dados estruturado, utilizando pandas para leitura e consulta.

A funcao principal e select(), que opera como um SELECT do SQL:
    SELECT * FROM feiras WHERE nome_oficial LIKE '%termo%' LIMIT 1

Os dados cobrem o periodo de 2020 a 2026.

LOGICA DE PRIORIDADE:
    O banco de dados so responde quando DUAS condicoes sao verdadeiras:
        1. Encontrou um registro unico para a feira mencionada
        2. A pergunta trata de um tema que existe como coluna no banco

    Se qualquer das duas condicoes falhar, retorna None e o chatbot
    busca a resposta no dataset de perguntas e respostas.

    Temas cobertos pelo banco de dados (colunas disponiveis):
        local, cidade, endereco, onde fica, realizacao
        organizador, quem organiza, responsavel
        periodicidade, frequencia, anual, bienal
        ingresso, entrada, preco, gratuito, pago
        tematica, publico, tema, sobre o que

    Temas NAO cobertos pelo banco (buscados no dataset de P&R):
        homenageados, autores homenageados
        convidados, autores convidados
        programacao, atividades, oficinas
        historia, origem, quando surgiu
        datas especificas, proxima edicao
        recomendacoes, comparacoes entre feiras

Colunas do banco de dados:
    nome_oficial, cidade_estado, organizador, periodicidade,
    local_de_realizacao, politica_de_ingressos,
    publico_alvo_ou_tematica, fonte
"""

import re
import unicodedata
import logging
from typing import Optional

import pandas as pd


logger = logging.getLogger("ChatLitera.Database")


# ---------------------------------------------------------------------------
# Stopwords removidas antes da comparacao de palavras-chave
# ---------------------------------------------------------------------------
STOPWORDS_BUSCA = {
    "o", "a", "os", "as", "um", "uma", "uns", "umas",
    "de", "do", "da", "dos", "das", "em", "no", "na",
    "nos", "nas", "para", "por", "com", "ao", "aos",
    "e", "ou", "mas", "pois", "que", "se",
    "onde", "quando", "como", "qual", "quais", "quem",
    "ja", "nao", "sim", "mais", "muito", "pouco",
    "me", "se", "lhe", "te", "nos",
    "quero", "saber", "preciso", "gostaria",
    "sobre", "acerca", "informacao", "informacoes",
    "diz", "conta", "fala", "informa", "diga",
    "realizada", "acontece", "ocorre", "fica", "esta",
    "foi", "sao", "era", "tem", "ter", "vai", "vou",
    "na", "tem",
}

# ---------------------------------------------------------------------------
# Palavras-chave que indicam temas COBERTOS pelo banco de dados.
# Se a query contem ao menos uma dessas palavras, o banco pode responder.
# ---------------------------------------------------------------------------
TEMAS_COBERTOS = {
    # local / cidade / endereco
    "local", "cidade", "estado", "endereco", "onde", "fica",
    "localizacao", "realizacao", "realizada", "acontece", "ocorre",
    "rua", "avenida", "bairro", "cep", "pavilhao", "centro",
    # organizador
    "organizador", "organiza", "organizacao", "responsavel",
    "quem", "promotor", "realiza",
    # periodicidade
    "periodicidade", "frequencia", "anual", "bienal",
    "cada", "quantos", "anos", "periodo",
    # ingresso / entrada / preco
    "ingresso", "ingressos", "entrada", "entradas",
    "preco", "precos", "valor", "valores", "custa",
    "gratuito", "gratuita", "gratis", "pago", "paga",
    "cobrado", "cobra", "free",
    # tematica / publico-alvo
    "tematica", "temas", "tema", "sobre",
    "publico", "voltada", "voltado", "perfil",
    "alvo", "foco",
    # o que e (descricao geral)
    "o que", "que e", "explica", "conta", "fale",
    "descricao", "descricao",
}

# ---------------------------------------------------------------------------
# Palavras-chave que indicam temas NAO cobertos pelo banco de dados.
# Se a query contem qualquer uma dessas, o banco passa para o dataset de P&R.
# ---------------------------------------------------------------------------
TEMAS_NAO_COBERTOS = {
    # autores homenageados
    "homenageado", "homenageados", "homenageada", "homenageadas",
    "homenagem", "homenageia", "homenageou",
    # autores convidados
    "convidado", "convidados", "convidada", "convidadas",
    "convite", "convidou", "participou", "participaram",
    "esteve", "estiveram", "foram", "autor", "autora",
    "autores", "autoras", "escritor", "escritora",
    "escritores", "escritoras",
    # programacao e atividades
    "programacao", "programa", "atividade", "atividades",
    "oficina", "oficinas", "bate-papo", "debate", "debates",
    "lancamento", "lancamentos", "workshop",
    # historia e origem
    "historia", "historico", "origem", "surgiu", "fundada",
    "criada", "criou", "quando surgiu", "como surgiu",
    # datas especificas
    "proxima", "proximo", "edicao", "edicoes", "data", "datas",
    "mes", "quando vai", "quando sera",
    # recomendacoes
    "recomenda", "recomendo", "melhor", "vale a pena",
    "devo ir", "sugere", "sugestao",
}


def normalizar(texto: str) -> str:
    """
    Remove acentos, converte para minusculas e remove pontuacao.

    Args:
        texto: texto de entrada

    Returns:
        texto normalizado sem acentos, minusculas e sem pontuacao
    """
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.lower()
    texto = re.sub(r"[^\w\s]", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto


def _palavras_relevantes(texto: str) -> set:
    """
    Retorna palavras relevantes do texto (sem stopwords).

    Args:
        texto: texto ja normalizado

    Returns:
        conjunto de palavras apos remocao de stopwords
    """
    return set(normalizar(texto).split()) - STOPWORDS_BUSCA


def _tema_coberto_pelo_banco(query: str) -> bool:
    """
    Verifica se o tema da pergunta e coberto pelas colunas do banco de dados.

    Regra:
        - Se a query contem palavra de TEMAS_NAO_COBERTOS -> False (vai para P&R)
        - Se a query contem palavra de TEMAS_COBERTOS     -> True  (banco responde)
        - Se nao contem nenhuma das duas listas           -> True  (banco tenta)

    Args:
        query: pergunta do usuario normalizada

    Returns:
        True se o banco de dados pode responder, False se deve ir para P&R
    """
    query_norm = normalizar(query)
    palavras   = set(query_norm.split())

    # Verifica primeiro os temas NAO cobertos (tem prioridade)
    if palavras & TEMAS_NAO_COBERTOS:
        logger.debug(
            "Tema nao coberto pelo banco: %s",
            palavras & TEMAS_NAO_COBERTOS,
        )
        return False

    return True


class Database:
    """
    Camada de acesso ao banco de dados de feiras literarias.

    Carrega o CSV estruturado com pandas e fornece a funcao select()
    para consulta por similaridade de palavras-chave, com verificacao
    previa do tema da pergunta.
    """

    def __init__(self, csv_path: str):
        """
        Inicializa o banco de dados carregando o CSV com pandas.

        Args:
            csv_path: caminho para banco-de-dados_feiras_festivais_literarios.csv
        """
        self._df: pd.DataFrame = pd.read_csv(csv_path, encoding="utf-8")
        self._indice: list = []
        self._construir_indice()
        logger.info(
            "Banco de dados carregado: %d registros (2020-2026).",
            len(self._df),
        )

    def _construir_indice(self):
        """
        Constroi o indice de busca a partir de nome_oficial e cidade_estado.
        Cada entrada e uma tupla (conjunto_palavras_relevantes, linha_df).
        """
        for _, row in self._df.iterrows():
            nome_norm   = normalizar(str(row["nome_oficial"]))
            cidade_norm = normalizar(str(row["cidade_estado"]))
            palavras    = _palavras_relevantes(nome_norm + " " + cidade_norm)
            self._indice.append((palavras, row))

    def select(self, query: str) -> Optional[pd.Series]:
        """
        Funcao SELECT: consulta o banco de dados em busca do registro
        mais relevante para a query do usuario.

        Retorna None quando:
            - O tema da pergunta nao e coberto pelas colunas do banco
            - Nenhum registro tem score >= 1
            - Mais de um registro tem o mesmo score (ambiguidade)

        Nesses casos o chatbot busca a resposta no dataset de perguntas
        e respostas (perguntas-respostas_feiras_literarias.csv).

        Args:
            query: mensagem do usuario

        Returns:
            pd.Series com os dados do registro, ou None
        """
        # Verifica se o tema da pergunta e coberto pelo banco
        if not _tema_coberto_pelo_banco(query):
            logger.debug("Banco de dados: tema nao coberto, encaminhando para P&R.")
            return None

        palavras_query = _palavras_relevantes(query)
        if not palavras_query:
            return None

        melhor_score = 0
        melhor_linha = None
        n_melhores   = 0

        for palavras_indice, row in self._indice:
            score = len(palavras_query & palavras_indice)
            if score > melhor_score:
                melhor_score = score
                melhor_linha = row
                n_melhores   = 1
            elif score == melhor_score and score > 0:
                n_melhores += 1

        if melhor_score >= 1 and n_melhores == 1:
            logger.debug(
                "Banco de dados: match '%s' com score %d.",
                melhor_linha["nome_oficial"],
                melhor_score,
            )
            return melhor_linha

        return None

    def formatar_resposta(self, row: pd.Series) -> str:
        """
        Formata os dados de um registro em resposta em portugues brasileiro.

        Args:
            row: linha do DataFrame retornada por select()

        Returns:
            string formatada pronta para exibicao ao usuario
        """
        nome        = str(row["nome_oficial"])
        cidade      = str(row["cidade_estado"])
        organizador = str(row["organizador"])
        period      = str(row["periodicidade"])
        local       = str(row["local_de_realizacao"])
        ingressos   = str(row["politica_de_ingressos"])
        tematica    = str(row["publico_alvo_ou_tematica"])

        return (
            f"Com base nas informacoes mais recentes disponiveis (periodo 2020-2026), "
            f"veja o que temos sobre {nome}:\n\n"
            f"Cidade/Estado: {cidade}\n"
            f"Local de realizacao: {local}\n"
            f"Organizador: {organizador}\n"
            f"Periodicidade: {period}\n"
            f"Politica de ingressos: {ingressos}\n"
            f"Publico-alvo e tematica: {tematica}"
        )
