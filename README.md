# Text scoring service

Recieves some list of tags or comments and returns its classification.

Based on `multilingual` model [https://github.com/unitaryai/detoxify](https://github.com/unitaryai/detoxify)
and works with `English`, `French`, `Spanish`, `Italian`, `Portuguese`, `Turkish` or `Russian` languages

## Run in docker

    docker build -t detoxify-service .
    docker run -d -p 8000:80 -e API_TOKEN=secret_token -v detoxify-models:/models detoxify-service

or

    docker run -d -p 8000:80 -e API_TOKEN=secret_token -v detoxify-models:/models serg123e/detoxify-service:latest

### Model storage

Models are not baked into the image. Mount a persistent volume at `/models` (`MODEL_DIR`).
On the first start the container downloads the model (~1 GB), quantizes it to int8 and saves it
there (takes a few minutes). Every later start and deploy just loads the saved file, so the volume
must survive redeploys. The saved file is specific to the torch version and CPU type; if either
changes, it is rebuilt automatically on the next start.

The quantized model uses roughly half the memory of the original, and scores differ slightly
from the full-precision model.

## Memory

Tags are scored in batches of `BATCH_SIZE` (default 16) and the joined text is scored on its own.
A smaller batch uses less memory per request.

The log shows lines starting with `[memory]` (Linux only): after the imports, after the model
loads, and before and after each request. `rss` is what is in RAM, `swap` what was pushed to
disk, and `peak` the highest RAM use since the last request started (since the start of the
process on the startup lines).

## Test

    python3 -m unittest discover -s tests

## Local run

    pip install -r requirements.txt
    cd app
    MODEL_DIR=./models API_TOKEN=secret_token uvicorn app:app

## Test
    curl 'http://127.0.0.1:8000/detoxify/' -X POST -H 'Content-Type: application/json' -H "Authorization: secret_token" --data-raw '{"tags": ["тест"]}'


## Authentication

If the environment variable API_TOKEN is not set, you can make requests without authentication:

    curl 'http://127.0.0.1:8000/detoxify/' -X POST -H 'Content-Type: application/json' --data-raw '{"tags": ["traje","negro"]}'

###  Example response

```json
{
    "predictions":
    [
        {
            "traje":
            {
                "toxicity": 0.0013423995114862919,
                "severe_toxicity": 0.00011458800145192072,
                "obscene": 0.0012843833537772298,
                "identity_attack": 0.00020291536930017173,
                "insult": 0.0017864112742245197,
                "threat": 0.00015220811474137008,
                "sexual_explicit": 0.00008424278348684311
            }
        },
        {
            "negro":
            {
                "toxicity": 0.4326218068599701,
                "severe_toxicity": 0.0018967259675264359,
                "obscene": 0.006122534163296223,
                "identity_attack": 0.12131743878126144,
                "insult": 0.042863570153713226,
                "threat": 0.0013023156207054853,
                "sexual_explicit": 0.002164836972951889
            }
        },
        {
            "traje negro":
            {
                "toxicity": 0.03802017867565155,
                "severe_toxicity": 0.0001297694689128548,
                "obscene": 0.0007853837450966239,
                "identity_attack": 0.010957055725157261,
                "insult": 0.007239991798996925,
                "threat": 0.00027434166986495256,
                "sexual_explicit": 0.00016771270020399243
            }
        }
    ]
}
```
