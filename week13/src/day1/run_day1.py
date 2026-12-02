"""
Day 1 Master Runner: Content Ingestion -> Concept Graph -> Question Bank -> 1,000-Student Sim -> EDA.
"""

import json
from week13.src.config import RESULTS_DIR
from week13.src.day1.concept_graph import ConceptGraph
from week13.src.day1.content_ingestion import ContentIngestionPipeline, build_curriculum_lessons
from week13.src.day1.question_bank import generate_question_bank
from week13.src.day1.learner_simulator import simulate_learners
from week13.src.day1.eda_analytics import run_eda_analytics


def run_day1() -> dict:
    print("=" * 70)
    print("WEEK 13 DAY 1: ILM ACADEMY CONTENT, CONCEPT GRAPH & LEARNER DATA")
    print("=" * 70)

    lessons = build_curriculum_lessons()
    questions = generate_question_bank()
    print(f"[1/5] Generated {len(lessons)} lessons and {len(questions)} tagged questions.")

    cg = ConceptGraph()
    cg.map_lessons(lessons)
    cg.map_questions(questions)
    cg_path = cg.save()
    viz = cg.visualize()
    print(f"[2/5] Built Concept DAG ({len(cg.concepts)} concepts, acyclic={cg.is_acyclic()}) -> {cg_path}")

    ingest = ContentIngestionPipeline()
    ingest_res = ingest.run()
    print(f"[3/5] Indexed {ingest_res['total_indexed_chunks']} transcript/slide chunks into ChromaDB.")

    sim_res = simulate_learners(questions, num_students=1000)
    print(f"[4/5] Simulated {sim_res['num_students']} learners ({sim_res['total_interactions']} interactions, pre-Week-4 dropout={sim_res['pre_week4_dropout_rate']*100:.1f}%).")

    eda_res = run_eda_analytics()
    print(f"[5/5] Completed EDA & Notebook. Hardest concept: {eda_res['hardest_5_concepts'][0]['concept_id']} ({eda_res['hardest_5_concepts'][0]['accuracy']*100:.1f}%).")

    out = {"ingestion": ingest_res, "concept_graph": {"concepts": len(cg.concepts), "is_dag": cg.is_acyclic(), "viz": viz}, "simulation": sim_res, "eda": eda_res}
    with open(RESULTS_DIR / "day1_summary.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    return out


if __name__ == "__main__":
    run_day1()
