# Research Scout Agent

Input (prompts) kan findes i filen 'prompts.jsonl'.
Output kan findes i 'outputs.jsonl'.

## Instruktioner til kørsel

Start ollama og kør herefter `main.py` filen:

```sh
$ python3 main.py
```

Programmet har følgende afhængigheder:
- Python
- autogen
- ollama (køres på `localhost:11434`)

API nøgler er ikke nødvendige.

## Kort reflection

### What worked well?

AI agenten virker godt overordnet set. Den kan forstå prompts skrevet i naturligt sprog og skabe en forespørgsel til OpenAlex APIen.

### What failed or was unreliable?

6 ud af 11 prompts fejlede, da AI agenten ikke kunne finde et resultat.

### How often did the agent need tool calls?

Alle prompts endte i at agenten brugte værktøjet, der kalder OpenAlex APIen, hvilket også er den forventede opførsel.

### Did the LLM ever hallucinate?

Så vidt jeg kan se, er alle resultaterne fra LLMen korrekte, dog vidste jeg ikke helt hvordan jeg skulle bekræfte antallet af citeringer (men taller matcher det, som OpenAlex APIen returnerer).

### How did you prevent incorrect answers?

For at undgå forkerte svar, inkluderede jeg instruktioner i prompten, der fortæller LLMen, at den ikke skal forsøge at gætte sig til svaret.

### What would you improve with more time?

Da 6 ud af 11 prompts fejlede med intet resultat, ville jeg forsøge at forbedre på det. Det kunne forbedres f.eks. ved at lade AI agenten kan bruge mere end en API/værktøj. En anden måde ville være, at lade en AI agent forbedre prompten.
