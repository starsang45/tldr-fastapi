import os
import asyncio
import requests
import time
import numpy as np
from dotenv import load_dotenv

load_dotenv()

from datasets import Dataset, Sequence, Value, Features
from ragas import evaluate
from ragas.run_config import RunConfig
from ragas.metrics import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
)

from eval_dataset import mlb_dataset

BASE_URL = "http://localhost:8000/api"


def ingest_url(url: str) -> bool:
    try:
        response = requests.post(
            f"{BASE_URL}/ingest",
            json={"url": url},
            timeout=60,
        )
        if response.status_code == 200:
            print(f"  Ingested: {url}")
            return True
        else:
            print(f"  Failed: {url}: {response.status_code}")
            return False
    except Exception as e:
        print(f"  Error: {e}")
        return False


def query(question: str) -> dict:
    try:
        response = requests.post(
            f"{BASE_URL}/query",
            json={"question": question},
            timeout=30,
        )
        if response.status_code == 200:
            data = response.json()
            return {
                "answer":   data.get("answer", ""),
                "contexts": data.get("contexts", []),
            }
        else:
            return {"answer": "", "contexts": []}
    except Exception as e:
        print(f"  Error: {e}")
        return {"answer": "", "contexts": []}


def main():
    print("=" * 60)
    print("Step 1: Ingesting 20 MLB team URLs into Pinecone...")
    print("=" * 60)

    for item in mlb_dataset:
        ingest_url(item["url"])
        time.sleep(1)

    print(f"\nIngested {len(mlb_dataset)} URLs.")

    print("\n" + "=" * 60)
    print("Step 2: Running 60 questions through RAG pipeline...")
    print("=" * 60)

    ragas_data = {
        "question":     [],
        "answer":       [],
        "contexts":     [],
        "ground_truth": [],
    }

    total = 0
    for item in mlb_dataset:
        team = item["url"].split("/")[-1].replace("_", " ")
        print(f"\n{team}")

        for question, ground_truth in zip(item["questions"], item["ground_truths"]):
            result = query(question)
            ragas_data["question"].append(question)
            ragas_data["answer"].append(result["answer"])
            ragas_data["contexts"].append(
                result["contexts"] if result["contexts"] else [""]
            )
            ragas_data["ground_truth"].append(ground_truth)
            total += 1
            print(f"  Q{total}: {question[:60]}...")
            time.sleep(0.5)

    print(f"\nCompleted {total} queries.")

    print("\n" + "=" * 60)
    print("Step 3: Evaluating with RAGAS...")
    print("=" * 60)

    features = Features({
        "question":     Value("string"),
        "answer":       Value("string"),
        "contexts":     Sequence(Value("string")),
        "ground_truth": Value("string"),
    })

    ragas_dataset = Dataset.from_dict(ragas_data, features=features)

    
    scores = evaluate(
        ragas_dataset,
        metrics=[
            Faithfulness(),
            AnswerRelevancy(),
            ContextPrecision(),
            ContextRecall(),
        ],
        run_config=RunConfig(
            timeout=120,
            max_retries=5,
            max_wait=30,
        ),
        raise_exceptions=False,  
    )

    df = scores.to_pandas()

    faithfulness_score      = df["faithfulness"].mean()
    answer_relevancy_score  = df["answer_relevancy"].mean()
    context_precision_score = df["context_precision"].mean()
    context_recall_score    = df["context_recall"].mean()

    print("\n" + "=" * 60)
    print("RAGAS Evaluation Results")
    print("=" * 60)
    print(f"  Faithfulness:      {faithfulness_score:.4f}")
    print(f"  Answer Relevancy:  {answer_relevancy_score:.4f}")
    print(f"  Context Precision: {context_precision_score:.4f}")
    print(f"  Context Recall:    {context_recall_score:.4f}")
    print("-" * 60)

    average = sum([
        faithfulness_score,
        answer_relevancy_score,
        context_precision_score,
        context_recall_score,
    ]) / 4
    print(f"  Average Score:     {average:.4f}")
    print("-" * 60)

    if average >= 0.8:
        print("  Target achieved: average score is above 0.8")
    else:
        print(f"  Target not met: need {0.8 - average:.4f} more to reach 0.8")

    print("=" * 60)


if __name__ == "__main__":
    main()