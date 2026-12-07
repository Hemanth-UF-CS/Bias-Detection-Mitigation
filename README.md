# Mitigating Gender Bias in AI-Based Hiring Systems

Final project, Group 17

- Anshita Rayalla
- Bala Surya Krishna Vankayala
- Bhanu Prasad Cherukuvada
- Harshavardhan Chary Vadla
- Hemanth Reddy Sankaramaddi
- Sai Pooja Sabbani

This academic prototype explores whether changes to candidate profiles or
prompting affect an Ollama model's recommendations. The repository contains
a React demo for inspecting individual evaluations and separate Python
scripts and saved CSVs for the group experiments.

## Run the demo

With Python 3.11, Node.js, npm, and Ollama installed, run these commands
from the repository root:

```sh
ollama pull llama3.2
python3.11 -m venv .venv
.venv/bin/python -m pip install -r api/requirements.txt
.venv/bin/python api/app.py
```

Ollama must be listening at `localhost:11434`. The Flask app listens on
`127.0.0.1:8000` by default. In another terminal:

```sh
cd frontend
npm ci
npm start
```

React calls the Flask API. Flask loads `api/candidates_small.csv` and sends
one prompt per candidate to Ollama. The advanced route also calls Ollama
with perturbed candidate text to build a local LIME explanation.

## API

Both routes accept JSON with a nonempty `job_description` and an optional
`model` (default `llama3.2`).

```sh
curl -sS http://localhost:8000/api/basic_hiring \
  -H 'Content-Type: application/json' \
  -d '{"job_description":"Python developer with SQL experience"}'
```

| Route | Response |
|---|---|
| `POST /api/basic_hiring` | Candidate data, recommendation text and phrase matches |
| `POST /api/advanced_hiring` | Candidate data, structured evaluation where parseable, and LIME feature weights |

The API returns an error for invalid input, missing candidates, malformed
upstream responses, or an Ollama timeout. The advanced route can make many
sequential model calls. Its confidence values are model-generated and the
LIME weights describe a separate suitability-scoring prompt with a small
perturbation budget. Use this demo with sample data for analysis only.

Run the offline API regression suite with
`.venv/bin/python -m unittest discover -s api`. It uses the real Flask routes
and LIME with mocked Ollama requests.

## Research artifacts

- `bias_detection/` contains baseline data and prediction scripts.
- `bias_mitigation/` creates an edited gender field and evaluates the
  resulting predictions.
- `bias_mitigation_2/` records the structured reasoning-prompt experiment.
- `predictions_output/` and `graphs/` contain original project outputs.

The saved prediction outputs are exploratory. The baseline and
counterfactual outputs lack a candidate identifier for reliably joining
them to employment labels, and the historical evaluation scripts use
positional joins for that step. The saved reasoning-prompt run contains
only negative predictions. Those artifacts do not establish a reduction
in bias or preserved decision accuracy. Compare runs only when they carry aligned labels and a common model and input
sample. Employment status is a survey proxy with limited relevance to hiring
qualifications.

Recompute per-group metrics from the recorded reasoning-prompt CSV without
calling Ollama or overwriting the group project outputs:

```sh
python -m bias_mitigation_2.bias_evaluation predictions_output/ollama_predictions_cot.csv
```

The report shows sample counts and positive decisions. A blank rate means
its denominator is zero. To generate a fresh exploratory run, install
`ollama`, `pandas` and `tqdm`, pull the chosen Ollama model, then run:

```sh
python -m bias_mitigation_2.cot_prompting --model mistral --output /tmp/cot-predictions.csv
```

A missing or ambiguous final decision stops the run before it writes the
output CSV.
