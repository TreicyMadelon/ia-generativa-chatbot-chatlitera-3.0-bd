# src/vectorizer.py
"""
Vetorizador do ChatLitera 2.0 usando text-similarity-br.

MUDANCA EM RELACAO A VERSAO 1.0:
  Versao 1.0: CountVectorizer (Bag of Words) + similaridade de cosseno simples.
  Versao 2.0: text-similarity-br com Comparator.smart(), que combina:
    - Cosseno (TF-IDF): frequencia e raridade das palavras
    - Levenshtein:      distancia de edicao (captura erros de digitacao)
    - Fonetica PT-BR:   trata sons equivalentes no portugues
    - Entidades:        deteccao de valores monetarios, datas, modelos

INTERPRETACAO DOS SCORES (conforme documentacao da biblioteca):
  >= 0.85  -> match muito forte
  0.60-0.84 -> match provavel
  0.35-0.59 -> match incerto
  < 0.35   -> sem relacao semantica relevante

  Para o chatbot usamos threshold=0.40 como ponto de corte.
"""

import logging
from typing import Optional, Tuple

from text_similarity.api import Comparator


logger = logging.getLogger("ChatLitera.Vectorizer")


class TextSimilarityVectorizer:
    """
    Encapsula o Comparator.smart() do text-similarity-br para busca
    do par mais similar no corpus do dataset.
    """

    def __init__(self, corpus_sentences: list, responses: list):
        """
        Inicializa o Comparator e constroi o mapeamento input -> response.

        Args:
            corpus_sentences: lista de user_inputs pre-processados do CSV
            responses:        lista de respostas correspondentes (indices paralelos)
        """
        # Mapeamento texto -> resposta (ultima ocorrencia prevalece em duplicatas)
        self._response_map: dict = {
            q: r for q, r in zip(corpus_sentences, responses)
        }
        self.corpus_sentences = corpus_sentences

        logger.info("Inicializando Comparator text-similarity-br (smart mode)...")

        # Comparator.smart() combina TF-IDF, Levenshtein, fonetica PT-BR e entidades
        self.comp = Comparator.smart()

        logger.info("Comparator pronto. Corpus com %d entradas.", len(corpus_sentences))

    def get_most_similar(
        self, query: str, threshold: float = 0.40
    ) -> Tuple[Optional[str], float]:
        """
        Busca a entrada do corpus mais similar a query.

        Args:
            query:     texto pre-processado da pergunta do usuario
            threshold: score minimo para aceitar a resposta

        Returns:
            (resposta, score) se score >= threshold
            (None, score)    se nenhum resultado superar o limiar
        """
        # compare_batch: compara query contra todo o corpus
        # top_n=1: retorna apenas o melhor match
        # min_cosine=0.0: sem filtro por TF-IDF — o threshold final faz o corte
        results = self.comp.compare_batch(
            query,
            self.corpus_sentences,
            top_n=1,
            min_cosine=0.0,
        )

        if not results:
            logger.warning("compare_batch retornou lista vazia para: '%s'", query)
            return None, 0.0

        best = results[0]
        score: float    = best["score"]
        candidate: str  = best["candidate"]

        logger.debug("Match: '%s' | Score: %.4f", candidate, score)

        if score < threshold:
            return None, score

        response = self._response_map.get(candidate)
        if response is None:
            logger.warning("Candidato sem resposta no mapa: '%s'", candidate)
            return None, score

        return response, score
