import argparse
import json
from datetime import datetime

import requests

# URL do endpoint local do Ollama
URL = "http://localhost:11434/api/generate"


def ler_argumentos():
    """Lê os hiperparâmetros pela linha de comando (controle dinâmico)."""
    parser = argparse.ArgumentParser(
        description="Geração com Ollama (streaming) e salvamento em .txt"
    )
    parser.add_argument("--model", default="qwen2.5-coder:7b",
                        help="Modelo baixado no Ollama")
    parser.add_argument("--prompt",
                        default="Escreva um algoritmo de ordenação Bubble Sort em C bem documentado.",
                        help="Prompt enviado ao modelo")
    parser.add_argument("--temperature", type=float, default=0.2,
                        help="Temperatura (0.0 = determinístico)")
    parser.add_argument("--top_p", type=float, default=0.9,
                        help="Corte dinâmico de probabilidade (0.0 a 1.0)")
    parser.add_argument("--num_predict", type=int, default=300,
                        help="Limite máximo de tokens gerados (-1 = sem limite)")
    parser.add_argument("--think", action="store_true",
                        help="Ativa o modo de raciocínio (desligado por padrão)")
    parser.add_argument("--output", default=None,
                        help="Arquivo .txt de saída (padrão: nome com data e hora)")
    return parser.parse_args()


def main():
    args = ler_argumentos()

    if not 0.0 <= args.top_p <= 1.0:
        print("Erro: top_p deve estar entre 0.0 e 1.0.")
        return

    # Nome do arquivo de saída gerado automaticamente se não for informado
    arquivo = args.output or f"resposta_{datetime.now():%Y%m%d_%H%M%S}.txt"

    payload = {
        "model": args.model,
        "prompt": args.prompt,
        "options": {
            "temperature": args.temperature,
            "top_p": args.top_p,
            "num_predict": args.num_predict,
        },
        "stream": True,  # Recebe token por token em tempo real
        # Desliga o "raciocínio" de modelos que pensam antes de responder,
        # para que os tokens do num_predict sejam usados na resposta final
        "think": args.think,
    }

    texto_completo = ""  # Acumula os tokens para salvar no final

    try:
        response = requests.post(URL, json=payload, stream=True)
        response.raise_for_status()

        print("--- Iniciando Geração do Modelo (Streaming) ---")
        print(f"Parâmetros: temperature={args.temperature}, "
              f"top_p={args.top_p}, num_predict={args.num_predict}\n")

        for chunk in response.iter_lines():
            if chunk:
                data = json.loads(chunk.decode("utf-8"))

                token_text = data.get("response", "")
                texto_completo += token_text
                print(token_text, end="", flush=True)

                if data.get("done", False):
                    print("\n\n--- Geração Concluída ---")
                    print(f"Total de tokens avaliados: {data.get('eval_count', 0)}")

    except requests.exceptions.ConnectionError:
        print("Erro: Não foi possível conectar ao Ollama. "
              "Verifique se o serviço está rodando localmente (ollama serve).")
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")
    finally:
        # Salva o que foi gerado, mesmo que a geração tenha sido interrompida
        if texto_completo:
            with open(arquivo, "w", encoding="utf-8") as f:
                f.write(f"Modelo: {args.model}\n")
                f.write(f"Temperature: {args.temperature} | top_p: {args.top_p} "
                        f"| num_predict: {args.num_predict}\n")
                f.write(f"Prompt: {args.prompt}\n")
                f.write("-" * 60 + "\n")
                f.write(texto_completo)
            print(f"Resposta salva em: {arquivo}")


if __name__ == "__main__":
    main()
