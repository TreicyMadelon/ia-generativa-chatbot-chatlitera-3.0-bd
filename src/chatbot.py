# src/chatbot.py
"""
Modulo principal do ChatLitera 2.0.

Fluxo de processamento de uma mensagem:
    1. Validacao basica (mensagem vazia)
    2. Filtro rapido por palavras-chave fora do dominio literario
    3. Consulta ao banco de dados estruturado (src/database.py)
       -- Se encontrar registro: retorna resposta com dados atualizados (2020-2026)
    4. Fallback: busca por similaridade no dataset (text-similarity-br)
       -- Preprocessamento da query (aliases de dominio)
       -- Busca hibrida: TF-IDF + Levenshtein + Fonetica PT-BR
    5. Retorno da resposta ou mensagem de fallback

A mensagem "Deseja mais alguma informacao?" e responsabilidade do main.py,
mantendo este modulo focado exclusivamente na logica de resposta.
"""

import csv
import logging
import os
from typing import Optional

from src.preprocess import preprocess
from src.vectorizer import TextSimilarityVectorizer
from src.database import Database


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("ChatLitera")


# ---------------------------------------------------------------------------
# Palavras-chave de rejeicao rapida: verificadas antes da vetorizacao
# para economizar processamento em mensagens claramente fora do dominio.
# ---------------------------------------------------------------------------
OUT_OF_SCOPE_KEYWORDS = [
    "crime", "assassinato", "matar", "droga", "trafico",
    "partido", "eleicao", "futebol", "esporte",
    "investimento", "bolsa de valores",
    "namorado", "relacionamento",
    "receita", "culinaria",
    "briga", "violencia",
]

# Mensagem padrao para perguntas fora do escopo literario
_MSG_OUT_OF_SCOPE = (
    "Sou especializado apenas em feiras literarias brasileiras. "
    "Posso ajudar com informacoes sobre eventos, autores, datas, programacao, "
    "ingressos e curiosidades literarias do Brasil."
)

# Mensagem de fallback quando nenhuma resposta supera o limiar de similaridade
_MSG_FALLBACK = (
    "Nao entendi bem a pergunta. Voce pode me perguntar sobre:\n"
    "- Datas e edicoes de feiras\n"
    "- Locais e enderecos\n"
    "- Autores convidados e homenageados\n"
    "- Ingressos e precos\n"
    "- Programacao e atividades\n\n"
    "Exemplo: 'Quando e a Bienal do Rio?' ou 'Qual o local da FLIP?'"
)


class ChatLitera:
    """
    Chatbot especializado em feiras literarias brasileiras.

    Prioridade de resposta:
        1. Banco de dados (feiras_festivais_literarios.csv via pandas)
           Dados estruturados e atualizados (2020-2026).
        2. Dataset de similaridade (feiras_literarias.csv via text-similarity-br)
           Cobertura ampla de perguntas e respostas genericas.
    """

    def __init__(
        self,
        csv_path: str,
        db_path: str,
        similarity_threshold: float = 0.40,
    ):
        """
        Args:
            csv_path:             caminho para feiras_literarias.csv (dataset Q&A)
            db_path:              caminho para feiras_festivais_literarios.csv (banco de dados)
            similarity_threshold: score minimo do text-similarity-br para aceitar resposta
        """
        self.csv_path  = csv_path
        self.threshold = similarity_threshold

        # Listas paralelas: indice i corresponde ao mesmo par em ambas
        self.user_inputs: list = []  # textos pre-processados (para o vectorizer)
        self.responses: list  = []  # respostas correspondentes

        self._load_data()

        # Inicializa o vetorizador com os inputs pre-processados do corpus
        self.vectorizer = TextSimilarityVectorizer(self.user_inputs, self.responses)

        # Inicializa o banco de dados estruturado
        self.database = Database(db_path)

    def _load_data(self):
        """
        Le o CSV de perguntas e respostas e popula as listas paralelas.
        Aplica pre-processamento (aliases) nos user_inputs para consistencia
        com as queries que chegam pelo main.py.
        Linhas com campos vazios sao ignoradas.
        """
        with open(self.csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                user_input = row["user_input"].strip()
                response   = row["response"].strip()

                if not user_input or not response:
                    continue

                self.user_inputs.append(preprocess(user_input))
                self.responses.append(response)

        logger.info("Dataset carregado: %d pares de perguntas e respostas.", len(self.responses))

    def _is_out_of_scope(self, message: str) -> bool:
        """
        Verifica se a mensagem contem palavras-chave fora do dominio literario.
        Verificacao rapida feita antes da vetorizacao para economizar recursos.

        Args:
            message: mensagem original do usuario

        Returns:
            True se a mensagem for claramente fora do escopo
        """
        msg_lower = message.lower()
        return any(kw in msg_lower for kw in OUT_OF_SCOPE_KEYWORDS)

    def get_response(self, user_message: str) -> str:
        """
        Processa a mensagem e retorna a resposta mais adequada.

        Ordem de consulta:
            1. Banco de dados estruturado (dados atualizados 2020-2026)
            2. Dataset de similaridade (text-similarity-br)
            3. Fallback

        Args:
            user_message: texto digitado pelo usuario

        Returns:
            string com a resposta do chatbot
        """
        # Rejeita mensagens vazias
        if not user_message.strip():
            return "Por favor, envie uma mensagem para que eu possa ajudar."

        # Filtro rapido de conteudo fora do dominio
        if self._is_out_of_scope(user_message):
            return _MSG_OUT_OF_SCOPE

        # --- PRIORIDADE 1: Banco de dados estruturado ---
        # A funcao select() busca o registro mais relevante no banco de dados.
        # Retorna dados atualizados do periodo 2020-2026 quando encontra match.
        registro = self.database.select(user_message)
        if registro is not None:
            logger.info("Resposta via banco de dados: %s", registro["nome_oficial"])
            return self.database.formatar_resposta(registro)

        # --- PRIORIDADE 2: Dataset de similaridade (text-similarity-br) ---
        # Pre-processamento: lowercase + aliases de dominio criticos
        processed_query = preprocess(user_message)

        # Busca hibrida: TF-IDF + cosseno + Levenshtein + Fonetica PT-BR
        response, score = self.vectorizer.get_most_similar(
            processed_query, self.threshold
        )

        logger.debug("Similaridade: query='%s' | score=%.4f", processed_query, score)

        if response is None:
            return _MSG_FALLBACK

        return response
