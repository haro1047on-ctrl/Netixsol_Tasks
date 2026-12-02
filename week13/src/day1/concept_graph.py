"""
Day 1 — Task 2: Python Concept Graph (42 Concepts, Prerequisites, DAG Validation).
Maps every lesson and question to concepts, verifies zero cycles, and exports visualizations.
"""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from week13.src.config import DATA_DIR, DOCS_DIR, EDA_DIR


CONCEPTS_SPEC: List[Dict[str, Any]] = [
    # Module 1: Foundations (Week 1)
    {"id": "variables", "name": "Variables & Assignment", "week": 1, "difficulty": 1, "prereqs": []},
    {"id": "data_types", "name": "Primitive Data Types", "week": 1, "difficulty": 1, "prereqs": ["variables"]},
    {"id": "operators", "name": "Arithmetic & Logical Operators", "week": 1, "difficulty": 1, "prereqs": ["data_types"]},
    {"id": "io_basics", "name": "Input / Output & f-strings", "week": 1, "difficulty": 1, "prereqs": ["variables", "data_types"]},
    {"id": "type_casting", "name": "Type Conversion & Casting", "week": 1, "difficulty": 2, "prereqs": ["data_types", "io_basics"]},

    # Module 2: Control Flow (Week 2)
    {"id": "boolean_logic", "name": "Boolean Expressions & Truthiness", "week": 2, "difficulty": 2, "prereqs": ["operators"]},
    {"id": "conditionals", "name": "If / Elif / Else Statements", "week": 2, "difficulty": 2, "prereqs": ["boolean_logic"]},
    {"id": "while_loops", "name": "While Loops & Termination", "week": 2, "difficulty": 2, "prereqs": ["conditionals"]},
    {"id": "for_loops", "name": "For Loops & range()", "week": 2, "difficulty": 2, "prereqs": ["conditionals"]},
    {"id": "loop_control", "name": "Break, Continue & Nested Loops", "week": 2, "difficulty": 3, "prereqs": ["while_loops", "for_loops"]},

    # Module 3: Data Structures (Week 3)
    {"id": "strings", "name": "Strings, Slicing & Methods", "week": 3, "difficulty": 2, "prereqs": ["for_loops", "type_casting"]},
    {"id": "lists", "name": "Lists & Mutability", "week": 3, "difficulty": 2, "prereqs": ["for_loops"]},
    {"id": "tuples", "name": "Tuples & Unpacking", "week": 3, "difficulty": 2, "prereqs": ["lists"]},
    {"id": "dictionaries", "name": "Dictionaries & Hashing", "week": 3, "difficulty": 3, "prereqs": ["lists"]},
    {"id": "sets", "name": "Sets & Set Operations", "week": 3, "difficulty": 3, "prereqs": ["lists"]},
    {"id": "list_comprehensions", "name": "List & Dict Comprehensions", "week": 3, "difficulty": 4, "prereqs": ["lists", "dictionaries", "loop_control"]},

    # Module 4: Functions & Recursion (Week 4)
    {"id": "functions_basics", "name": "Defining & Calling Functions", "week": 4, "difficulty": 3, "prereqs": ["loop_control", "lists"]},
    {"id": "parameters_args", "name": "Default, *args & **kwargs", "week": 4, "difficulty": 3, "prereqs": ["functions_basics", "tuples", "dictionaries"]},
    {"id": "scope_closures", "name": "Variable Scope & LEGB Rule", "week": 4, "difficulty": 4, "prereqs": ["functions_basics"]},
    {"id": "lambda_hof", "name": "Lambda, Map, Filter & Higher-Order Functions", "week": 4, "difficulty": 4, "prereqs": ["parameters_args", "list_comprehensions"]},
    {"id": "recursion", "name": "Recursion & Base Cases", "week": 4, "difficulty": 5, "prereqs": ["functions_basics", "scope_closures"]},
    {"id": "memoization", "name": "Memoization & Dynamic Programming Intro", "week": 4, "difficulty": 5, "prereqs": ["recursion", "dictionaries"]},

    # Module 5: Object-Oriented Programming (Week 5)
    {"id": "classes_objects", "name": "Classes, Objects & __init__", "week": 5, "difficulty": 3, "prereqs": ["functions_basics", "dictionaries"]},
    {"id": "methods_attributes", "name": "Instance vs Class Attributes & Methods", "week": 5, "difficulty": 3, "prereqs": ["classes_objects"]},
    {"id": "encapsulation", "name": "Encapsulation & Properties", "week": 5, "difficulty": 4, "prereqs": ["methods_attributes"]},
    {"id": "inheritance", "name": "Inheritance & super()", "week": 5, "difficulty": 4, "prereqs": ["classes_objects"]},
    {"id": "polymorphism", "name": "Polymorphism & Duck Typing", "week": 5, "difficulty": 4, "prereqs": ["inheritance"]},
    {"id": "dunder_methods", "name": "Magic / Dunder Methods", "week": 5, "difficulty": 5, "prereqs": ["polymorphism"]},

    # Module 6: Errors, Files & Modules (Week 6)
    {"id": "exceptions", "name": "Try / Except / Finally & Raising Errors", "week": 6, "difficulty": 3, "prereqs": ["conditionals", "functions_basics"]},
    {"id": "custom_exceptions", "name": "Custom Exception Classes", "week": 6, "difficulty": 4, "prereqs": ["exceptions", "inheritance"]},
    {"id": "file_io", "name": "Reading & Writing Text Files", "week": 6, "difficulty": 3, "prereqs": ["strings", "exceptions"]},
    {"id": "context_managers", "name": "With Statement & Context Managers", "week": 6, "difficulty": 4, "prereqs": ["file_io", "dunder_methods"]},
    {"id": "json_csv", "name": "JSON & CSV Serialization", "week": 6, "difficulty": 3, "prereqs": ["file_io", "dictionaries"]},
    {"id": "modules_packages", "name": "Modules, Packages & Virtual Environments", "week": 6, "difficulty": 3, "prereqs": ["functions_basics"]},

    # Module 7: Algorithms & Advanced Python (Week 7)
    {"id": "time_complexity", "name": "Big-O Time & Space Complexity", "week": 7, "difficulty": 4, "prereqs": ["loop_control", "recursion"]},
    {"id": "searching_algos", "name": "Linear & Binary Search", "week": 7, "difficulty": 4, "prereqs": ["lists", "time_complexity"]},
    {"id": "sorting_algos", "name": "Sorting Algorithms & Custom Keys", "week": 7, "difficulty": 4, "prereqs": ["lambda_hof", "time_complexity"]},
    {"id": "generators", "name": "Iterators, Generators & yield", "week": 7, "difficulty": 5, "prereqs": ["for_loops", "scope_closures"]},
    {"id": "decorators", "name": "Function Decorators", "week": 7, "difficulty": 5, "prereqs": ["scope_closures", "lambda_hof"]},

    # Module 8: Engineering & Applied Python (Week 8)
    {"id": "regex", "name": "Regular Expressions (re)", "week": 8, "difficulty": 4, "prereqs": ["strings"]},
    {"id": "unit_testing", "name": "Unit Testing with pytest", "week": 8, "difficulty": 4, "prereqs": ["functions_basics", "exceptions"]},
    {"id": "type_hints", "name": "Type Annotations & Dataclasses", "week": 8, "difficulty": 4, "prereqs": ["classes_objects", "parameters_args"]},
    {"id": "api_sqlite", "name": "REST APIs & SQLite Basics", "week": 8, "difficulty": 5, "prereqs": ["json_csv", "context_managers"]},
]


class ConceptGraph:
    """
    Directed Acyclic Graph (DAG) of Python concepts, prerequisites, lessons, and questions.
    """

    def __init__(self, concepts: Optional[List[Dict[str, Any]]] = None):
        self.concepts = concepts or CONCEPTS_SPEC
        self.graph = nx.DiGraph()
        self.concept_map: Dict[str, Dict[str, Any]] = {}
        self.lesson_map: Dict[str, List[str]] = {}
        self.question_map: Dict[str, List[str]] = {}
        self._build()

    def _build(self) -> None:
        for c in self.concepts:
            cid = c["id"]
            self.concept_map[cid] = dict(c)
            self.lesson_map[cid] = []
            self.question_map[cid] = []
            self.graph.add_node(
                cid,
                name=c["name"],
                week=c["week"],
                difficulty=c["difficulty"],
            )
        for c in self.concepts:
            for prereq in c["prereqs"]:
                if prereq not in self.concept_map:
                    raise ValueError(f"Unknown prerequisite '{prereq}' for '{c['id']}'")
                self.graph.add_edge(prereq, c["id"])

        if not self.is_acyclic():
            cycles = list(nx.simple_cycles(self.graph))
            raise ValueError(f"Concept graph contains cycles: {cycles}")

    def is_acyclic(self) -> bool:
        """Returns True iff the concept graph is a strict DAG with zero cycles."""
        return nx.is_directed_acyclic_graph(self.graph)

    def get_prerequisites(self, concept_id: str, recursive: bool = False) -> List[str]:
        if concept_id not in self.graph:
            return []
        if not recursive:
            return list(self.graph.predecessors(concept_id))
        return list(nx.ancestors(self.graph, concept_id))

    def get_dependents(self, concept_id: str) -> List[str]:
        if concept_id not in self.graph:
            return []
        return list(self.graph.successors(concept_id))

    def topological_order(self) -> List[str]:
        return list(nx.topological_sort(self.graph))

    def map_lessons(self, lessons: List[Dict[str, Any]]) -> None:
        for lesson in lessons:
            lid = lesson["lesson_id"]
            for cid in lesson.get("concept_ids", []):
                if cid in self.lesson_map and lid not in self.lesson_map[cid]:
                    self.lesson_map[cid].append(lid)

    def map_questions(self, questions: List[Dict[str, Any]]) -> None:
        for q in questions:
            qid = q["question_id"]
            cid = q["concept_id"]
            if cid in self.question_map and qid not in self.question_map[cid]:
                self.question_map[cid].append(qid)

    def save(self, out_path: Optional[Path] = None) -> Path:
        path = out_path or (DATA_DIR / "concept_graph.json")
        payload = {
            "total_concepts": len(self.concepts),
            "total_prerequisite_edges": self.graph.number_of_edges(),
            "is_dag": self.is_acyclic(),
            "topological_order": self.topological_order(),
            "concepts": [
                {
                    **self.concept_map[cid],
                    "mapped_lessons": self.lesson_map[cid],
                    "mapped_questions_count": len(self.question_map[cid]),
                }
                for cid in self.topological_order()
            ],
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        return path

    def visualize(self, png_path: Optional[Path] = None, html_path: Optional[Path] = None) -> Dict[str, str]:
        """Generates static PNG DAG layout and interactive Vis.js HTML visualization."""
        out_png = png_path or (EDA_DIR / "concept_graph.png")
        out_html = html_path or (DOCS_DIR / "concept_graph.html")

        # Layered layout by week
        pos = {}
        week_buckets: Dict[int, List[str]] = {}
        for cid in self.topological_order():
            wk = self.concept_map[cid]["week"]
            week_buckets.setdefault(wk, []).append(cid)

        for wk, cids in week_buckets.items():
            n = len(cids)
            for idx, cid in enumerate(cids):
                y = (idx - (n - 1) / 2.0) * 1.4
                pos[cid] = (wk * 2.5, y)

        fig, ax = plt.subplots(figsize=(18, 11))
        node_colors = [
            plt.cm.viridis((self.concept_map[n]["week"] - 1) / 7.0)
            for n in self.graph.nodes()
        ]
        nx.draw_networkx_edges(self.graph, pos, ax=ax, arrows=True, arrowsize=12, edge_color="#94a3b8", alpha=0.65, width=1.1)
        nx.draw_networkx_nodes(self.graph, pos, ax=ax, node_color=node_colors, node_size=650, edgecolors="#0f172a", linewidths=1.0)
        labels = {n: f"{n}\n(W{self.concept_map[n]['week']})" for n in self.graph.nodes()}
        nx.draw_networkx_labels(self.graph, pos, labels=labels, ax=ax, font_size=6.5, font_weight="bold")

        ax.set_title(
            f"Ilm Academy Python Curriculum Concept DAG ({len(self.concepts)} Concepts, {self.graph.number_of_edges()} Prerequisites, Acyclic={self.is_acyclic()})",
            fontsize=13,
            fontweight="bold",
        )
        ax.axis("off")
        plt.tight_layout()
        plt.savefig(out_png, dpi=160, bbox_inches="tight")
        plt.close(fig)

        # Interactive HTML
        nodes_js = [
            {
                "id": cid,
                "label": f"{self.concept_map[cid]['name']}\n(W{self.concept_map[cid]['week']})",
                "level": self.concept_map[cid]["week"],
                "title": f"ID: {cid} | Difficulty: {self.concept_map[cid]['difficulty']}/5 | Questions: {len(self.question_map[cid])}",
            }
            for cid in self.graph.nodes()
        ]
        edges_js = [{"from": u, "to": v, "arrows": "to"} for u, v in self.graph.edges()]

        html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Ilm Academy — Python Concept Graph</title>
  <script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
  <style>
    body {{ font-family: system-ui, sans-serif; margin: 0; padding: 16px; background: #0f172a; color: #e2e8f0; }}
    h2 {{ color: #38bdf8; margin-top: 0; }}
    #dag {{ width: 100%; height: 760px; border: 1px solid #334155; border-radius: 8px; background: #1e293b; }}
  </style>
</head>
<body>
  <h2>Ilm Academy — 43-Concept Python Prerequisite DAG (Cycle Check: {self.is_acyclic()})</h2>
  <div id="dag"></div>
  <script>
    var nodes = new vis.DataSet({json.dumps(nodes_js)});
    var edges = new vis.DataSet({json.dumps(edges_js)});
    var network = new vis.Network(document.getElementById('dag'), {{nodes: nodes, edges: edges}}, {{
      layout: {{ hierarchical: {{ direction: 'LR', sortMethod: 'directed', levelSeparation: 220, nodeSpacing: 90 }} }},
      nodes: {{ shape: 'box', color: {{ background: '#0284c7', border: '#38bdf8' }}, font: {{ color: '#ffffff', size: 12 }} }},
      edges: {{ color: '#94a3b8', smooth: true }},
      physics: false
    }});
  </script>
</body>
</html>"""
        with open(out_html, "w", encoding="utf-8") as f:
            f.write(html)

        return {"png": str(out_png), "html": str(out_html)}
