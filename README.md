# Trabalho 3ª Etapa: das RNNs aos LLMs

Pesquisa teórica e execução prática individual, UNIPAC Barbacena.

Aluno: Gabriel Augusto Bedeschi Domingos

## Sobre o trabalho

O trabalho tem duas partes:

- **Parte 1 (pesquisa):** gargalo sequencial das RNNs, Transformers e Self-Attention, mecanismo Q, K, V e a pipeline de construção de um LLM (tokenização, pré-treinamento, SFT e alinhamento com RLHF/DPO).
- **Parte 2 (prática):** execução local de um LLM com o Ollama, experimento de temperatura e amostragem, e um script em Python que consome a API local com streaming de tokens.

## Conteúdo do repositório

| Arquivo | Descrição |
|---|---|
| `Trabalho_3a_Etapa_RNN_LLM.docx` | Relatório com a Parte 1 e o registro comentado dos testes da Parte 2 |
| `ollama_streaming.py` | Script em Python com streaming, controle de `top_p` e `num_predict` e salvamento da resposta em `.txt` |
| `cenario_A.txt`, `cenario_A2.txt` | Saídas com temperatura 0.0 (duas execuções) |
| `cenario_B.txt`, `cenario_B2.txt` | Saídas com temperatura 0.9 (duas execuções) |
| `cenario_C.txt` | Saída com temperatura 1.5 |
| `teste1.txt`, `teste2.txt`, `teste3.txt` | Testes de `top_p` e `num_predict` |

## Ambiente utilizado

- Windows 11
- AMD Ryzen 5 5600X, AMD Radeon RX 7600 (8 GB), 16 GB de RAM
- Ollama 0.40.17
- Modelo: `qwen3.5:4b`
- Python 3 com a biblioteca `requests`

## Como executar

1. Instale o Ollama (https://ollama.com) e baixe o modelo:

   ```
   ollama run qwen3.5:4b
   ```

   Na primeira vez o modelo é baixado. Depois, saia do chat com `/bye`; o Ollama continua rodando em segundo plano.

2. Instale a dependência do script:

   ```
   pip install requests
   ```

3. Rode o script:

   ```
   python ollama_streaming.py --model qwen3.5:4b
   ```

Os tokens aparecem em tempo real no terminal e, ao final, a resposta é salva em um arquivo `.txt`.

## Parâmetros do script

| Argumento | Padrão | Descrição |
|---|---|---|
| `--model` | definido no código | Modelo baixado no Ollama |
| `--prompt` | Bubble Sort em C | Prompt enviado ao modelo |
| `--temperature` | 0.2 | Temperatura de amostragem (0.0 = determinístico) |
| `--top_p` | 0.9 | Corte de probabilidade acumulada (0.0 a 1.0) |
| `--num_predict` | 300 | Limite máximo de tokens gerados (-1 = sem limite) |
| `--output` | `resposta_AAAAMMDD_HHMMSS.txt` | Nome do arquivo de saída |
| `--think` | desligado | Liga o modo de raciocínio dos modelos que pensam antes de responder |

Por padrão o script envia `think: false`, porque o `qwen3.5:4b` escreve um raciocínio longo antes da resposta e isso consumiria os tokens do `num_predict`.

## Exemplos

Cenário A (determinístico):

```
python ollama_streaming.py --model qwen3.5:4b --temperature 0.0 --top_p 1.0 --num_predict 300 --output cenario_A.txt
```

Cenário B (criatividade controlada):

```
python ollama_streaming.py --model qwen3.5:4b --temperature 0.9 --top_p 0.9 --num_predict 300 --output cenario_B.txt
```

Cenário C (temperatura alta):

```
python ollama_streaming.py --model qwen3.5:4b --temperature 1.5 --top_p 1.0 --num_predict 300 --output cenario_C.txt
```

Testes de `top_p` e `num_predict`:

```
python ollama_streaming.py --model qwen3.5:4b --temperature 0.9 --top_p 0.5 --num_predict 300 --output teste2.txt
python ollama_streaming.py --model qwen3.5:4b --temperature 0.9 --top_p 0.9 --num_predict 50 --output teste3.txt
```

## Resumo dos resultados

- Com temperatura 0.0, duas execuções geraram exatamente o mesmo texto (determinístico).
- Com temperatura 0.9, duas execuções geraram textos diferentes, ainda coerentes.
- Com temperatura 1.5, a resposta colapsou: apareceram palavras inventadas, caractere de outro idioma e código com erros de sintaxe.
- Reduzir o `top_p` para 0.5 aproximou a resposta da versão determinística.
- O `num_predict` apenas define o ponto de corte da resposta.

Os detalhes estão no relatório.
