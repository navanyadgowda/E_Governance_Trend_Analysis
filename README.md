# Apache Kafka-Based Trend Analysis System for E-Governance

An undergraduate Big Data Analysis project that demonstrates grievance ingestion,
NLP-based category prediction, rule-based sentiment/urgency analysis, streaming
trend calculations, and a Streamlit dashboard.

> **Data transparency:** The supplied CSV files are synthetic. They contain no
> original timestamps and no human-labelled sentiment. Kafka replay timestamps
> represent ingestion time only. Sentiment and urgency are rule-based estimates,
> not validated ground truth.

## 1. Project contents

- `data/grievances_synthetic.csv` — 3,110 records for training and historical analysis.
- `data/grievances_holdout_templates.csv` — 614 separate records reserved for final evaluation.
- `src/nlp/` — text normalization, classifier inference, sentiment/urgency rules.
- `src/kafka_io/` — Kafka producer, consumer, client and topic creation.
- `src/processing/` — complaint enrichment pipeline.
- `src/storage/` — SQLite persistence.
- `src/trends/` — windowed trend calculations.
- `dashboard/pages/` — eight Streamlit dashboard pages.
- `scripts/` — model training, Kafka topic setup, consumer and replay commands.
- `tests/` — automated tests.

## 2. Requirements

Recommended on Windows 10/11:
- Python 3.11 (matches the Docker image)
- Docker Desktop with WSL 2 enabled
- 8 GB RAM recommended
- Internet connection for first-time dependency/image downloads

The included serialized model was produced with scikit-learn 1.9.1. The
`requirements.txt` pins that version to reduce joblib compatibility warnings.
If you retrain the model with a different scikit-learn version, keep the
training and inference versions aligned.

## 3. Setup on Windows

Open PowerShell in this project folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in the current PowerShell window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Copy `.env.example` to `.env` only if you need to override defaults. Do not put
passwords or private tokens in files that you share.

## 4. Train and evaluate the classifier

```powershell
python scripts/train_model.py
```

The training script uses `grievances_synthetic.csv` for training/model selection
and `grievances_holdout_templates.csv` for the final holdout evaluation.
Do not use the holdout file for training or tuning. Review the generated
`models/evaluation_metrics.json` for the actual results on your machine.

The saved model artifacts are version-sensitive. If loading fails, install the
pinned dependencies and retrain using the command above.

## 5. Run the dashboard in standalone mode

The dashboard can start without a running Kafka broker; complaint submissions
will use the project's standalone processing fallback where implemented.

```powershell
streamlit run app.py
```

Open `http://localhost:8501`.

## 6. Run the complete Kafka stack with Docker

Start Docker Desktop first. From the project folder:

```powershell
docker compose up --build
```

Then open `http://localhost:8501`.

Stop the stack with:

```powershell
docker compose down
```

To remove persisted Kafka/database volumes (this deletes stored runtime data):

```powershell
docker compose down -v
```

Do not run the volume-removal command unless you intend to erase the runtime
Kafka and SQLite data.

## 7. Kafka replay and processing

With the Docker stack running, the consumer service is configured to listen to
`grievances.raw`, enrich records, publish valid results to `grievances.enriched`,
send invalid messages to `grievances.dlq`, and store valid records in SQLite.

For a local/manual workflow, start Kafka first, create topics, start the consumer,
then run the replay script. Check the script help before use:

```powershell
python scripts/create_topics.py
python scripts/run_consumer.py
python scripts/replay_complaints.py --help
```

Kafka broker address defaults to `localhost:9092` on the host and `kafka:29092`
inside Docker. Environment variables in `.env` can override configuration.

## 8. Run tests

```powershell
python -m pytest -v
```

The test suite covers data loading, classifier behavior, sentiment rules,
database operations, trends and processing pipeline behavior. Unit tests do not
prove that a live Kafka broker or full Docker deployment works; verify those
separately with Docker Desktop running.

## 9. Interpretation and limitations

- The dataset is synthetic and should not be represented as real government data.
- Dataset row order is shuffled and must not be interpreted as chronology.
- Kafka replay produces a demonstration stream; its timestamps are ingestion
  timestamps, not the dates on which citizens originally submitted complaints.
- Sentiment and urgency are rule-based signals. They are not trained on
  labelled sentiment data and should not be presented as validated sentiment
  accuracy.
- A scenario replay/surge is simulated and must be labelled as such.
- Classification quality should be reported using the separate holdout dataset,
  alongside per-category precision, recall and F1. Do not claim that a high
  training/CV score guarantees performance on new real-world complaints.

## 10. Academic demonstration flow

1. Explain the problem and synthetic dataset.
2. Show the historical dataset analysis.
3. Explain the TF-IDF word/character features and category classifier.
4. Start Kafka and show producer-to-consumer message flow.
5. Submit a new complaint and inspect its predicted category, rule-based
   sentiment/urgency and stored result.
6. Show ingestion-time trend charts and clearly label replay/scenario data.
7. Show holdout metrics and discuss weak categories honestly.

## 11. Troubleshooting

**Docker command not found:** Install/start Docker Desktop, enable WSL 2 integration,
reopen PowerShell and run `docker --version`.

**Port 8501 or 9092 is already in use:** Stop the other process or change the
host-side port mapping in `docker-compose.yml`.

**Kafka is not reachable:** Check `docker compose ps` and
`docker compose logs kafka`. The host uses `localhost:9092`; containers use
`kafka:29092`.

**Model loading warning/error:** Activate the project virtual environment,
install `requirements.txt`, then run `python scripts/train_model.py`.

**Missing CSV:** Confirm both supplied CSV files are in the `data/` folder with
the exact filenames shown above.

## Model Results and Limitations (latest run)

| Configuration | Holdout accuracy | Macro F1 |
|---|---|---|
| TF-IDF + Logistic Regression (ML only) | 53.4% | 0.52 |
| ML + keyword lexicon (hybrid, deployed) | 87.1% | 0.87 |
| Hybrid on the untouched test half (n=307) | 88.0% | 0.87 |

- The lexicon blend weight (0.4) was tuned on one half of the holdout set; the other half was kept untouched, and both halves give similar results.
- Both datasets are **synthetic and template-based**. The holdout has only a few templates repeated with different names, so these numbers do not show real-world accuracy.
- Weakest categories in the hybrid: Corruption & Bribery (recall ~0.32) and Healthcare & Hospitals (recall ~0.41).
- Sentiment is rule-based. Greetings and sign-offs are stripped before urgency/protest detection. Complaints default to Negative; Neutral and Positive only trigger on questions or appreciation.
- Pipeline throughput (`python scripts/benchmark_throughput.py`): about 300 messages/second on one process, excluding Kafka I/O. This varies by machine.
