# main.py
"""
Ponto de entrada do ChatLitera 3.0.

Uso:
    python main.py

Pre-requisito: os arquivos de dados devem existir em data/.
Se perguntas-respostas_feiras_literarias.csv nao existir, execute:
    python src/generate_dataset.py
"""

import sys
import os
import warnings
import logging

# Suprime todos os warnings de bibliotecas externas (pandas, numexpr, etc.)
warnings.filterwarnings("ignore")

# Suprime todos os logs de bibliotecas externas.
# Apenas mensagens criticas do proprio ChatLitera serao exibidas se necessario.
logging.disable(logging.CRITICAL)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.chatbot import ChatLitera


# Comandos que encerram o chat imediatamente
EXIT_COMMANDS = {"sair", "exit", "quit", "q"}

# Variacoes de "nao" que indicam que o usuario nao deseja mais informacoes
NAO_VARIANTS = {
    "nao", "nao.", "nao!", "não", "não.", "não!", "n",
    "nao obrigado", "nao obrigada",
    "nao preciso", "nao precisa",
    "nao quero", "nao desejo",
    "nada", "nada mais", "encerrar", "encerra",
    "tchau", "xau", "ate logo", "ate mais", "flw", "falou",
}

# Mensagem exibida apos cada resposta
_MSG_CONTINUA = (
    "Voce deseja alguma nova informacao? "
    "Para uma nova pergunta, envie sua duvida. "
    "Caso nao, envie 'nao'."
)

# Mensagem de despedida
_MSG_DESPEDIDA = (
    "Tudo bem! Espero ter ajudado. "
    "Ate logo e continue participando das feiras literarias do Brasil!"
)


def exibir_boas_vindas():
    """Exibe o cabecalho de boas-vindas do ChatLitera."""
    print()
    print("=" * 62)
    print("  ChatLitera 3.0 com bd")
    print("  Seu guia sobre feiras literarias brasileiras")
    print("=" * 62)
    print()
    print("  Bem-vindo! Aqui voce encontra informacoes atualizadas")
    print("  (periodo 2020-2026) sobre as principais feiras e")
    print("  festivais literarios do Brasil.")
    print()
    print("  Voce pode perguntar sobre:")
    print("    - Datas, locais e enderecos das feiras")
    print("    - Organizadores e politica de ingressos")
    print("    - Autores convidados e homenageados")
    print("    - Programacao e tematicas de cada evento")
    print()
    print("  Exemplos:")
    print("    'Onde acontece a FLIP?'")
    print("    'Qual o organizador da Bienal do Rio?'")
    print("    'A Feira do Livro de Porto Alegre e gratuita?'")
    print("    'Quem ja foi homenageado na FLIP?'")
    print()
    print("  Para encerrar, envie 'nao' apos qualquer resposta")
    print("  ou digite 'sair' a qualquer momento.")
    print()


def main():
    """
    Loop principal do ChatLitera 2.0.

    Fluxo:
        1. Exibe boas-vindas
        2. Inicializa o chatbot silenciosamente
        3. Entra em loop:
           a. Le mensagem do usuario
           b. Se for variacao de 'nao': despedida e encerra
           c. Se for comando de saida: encerra
           d. Caso contrario: processa, exibe resposta e convida a continuar
    """
    raiz = os.path.dirname(os.path.abspath(__file__))

    csv_path = os.path.join(raiz, "data", "perguntas-respostas_feiras_literarias.csv")
    db_path  = os.path.join(raiz, "data", "banco-de-dados_feiras_festivais_literarios.csv")

    if not os.path.exists(csv_path):
        print("Arquivo de dataset nao encontrado.")
        print("Execute primeiro:")
        print("    python src/generate_dataset.py")
        sys.exit(1)

    if not os.path.exists(db_path):
        print(f"Arquivo do banco de dados nao encontrado: {db_path}")
        sys.exit(1)

    exibir_boas_vindas()

    # Inicializa o chatbot (carrega dataset, banco de dados e modelo)
    # Todo o carregamento acontece aqui, silenciosamente para o usuario
    bot = ChatLitera(
        csv_path=csv_path,
        db_path=db_path,
        similarity_threshold=0.40,
    )

    print()

    while True:
        try:
            user_input = input("Voce: ").strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\nChatLitera: {_MSG_DESPEDIDA}")
            break

        if not user_input:
            continue

        if user_input.lower() in EXIT_COMMANDS:
            print(f"ChatLitera: {_MSG_DESPEDIDA}")
            break

        # Detecta variacoes de "nao"
        if user_input.lower() in NAO_VARIANTS:
            print(f"ChatLitera: {_MSG_DESPEDIDA}")
            break

        response = bot.get_response(user_input)
        print(f"\nChatLitera: {response}\n")
        print(f"ChatLitera: {_MSG_CONTINUA}\n")


if __name__ == "__main__":
    main()
