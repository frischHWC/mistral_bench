# Mistral Benchmark

This repository contains a benchmark for Mistral AI. 

Currently, it only tests chat completions by launching a series of complex questions in parallel and measures response time, hence replicating the behavior of a chatbot under multiple users' load .


## Requirements

- Python 3.13 or higher
- mistralai package (`pip install mistralai`)
- A mistral API Key


## Usage

Launch it with:

```bash
python main.py --api-key="${YOUR_MISTRAL_API_KEY}"
```

See results in: ``/tmp/output.csv`` and ``/tmp/output_answer.json``

To monitor only response time, avoid registering answers by adding parameters ``--no-register-answers``.



## Configuration

Check with:

```bash
python main.py --help
```


## Possible benchmarks

There are few configurations to make different benchmarks:

### Basic

This bench launch a set of questions in parallel, and measure response time.

This is the default.

```bash
python main.py --api-key="${YOUR_MISTRAL_API_KEY}"
```

### Summarize

This bench launch a set of long texts to summarize in parallel, and measure response time.


Its goal is to have long input token and small output token.

```bash
python main.py --api-key="${YOUR_MISTRAL_API_KEY}" --tool="summarize"
```


### Translate

This bench launch a set of long texts to translate to french in parallel, and measure response time.

Its goal is to have long input token and long output token.

```bash
python main.py --api-key="${YOUR_MISTRAL_API_KEY}" --tool="translate"
```

### OCR

This bench launch a set of pdf files to be analyzed by the OCR and get results back.

```bash
python main.py --api-key="${YOUR_MISTRAL_API_KEY}" --tool="ocr"
```