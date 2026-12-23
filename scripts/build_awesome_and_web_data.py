#!/usr/bin/env python3
"""Build Awesome-MOO-for-LLMs README.md, MIT LICENSE, enriched 207-paper KG JSON/JS, and compact artifact JS."""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parents[2]
REPO = Path(__file__).resolve().parents[1]
SCRATCH = Path(r"C:\Users\libs\.gemini\antigravity\brain\d1f42900-2bb7-483b-a6e5-0c45900ed0a0\scratch")

sys.path.insert(0, str(ROOT / "rag-kb"))
from bibtex_parser import parse_bibtex  # noqa: E402


ENRICHED_FIVE: dict[str, dict[str, Any]] = {
    "Bai2022training": {
        "dual_role": "MOO_for_LLM",
        "primary_space": "S1_Parameter_Gradient_Space",
        "spaces": ["S1_Parameter_Gradient_Space"],
        "mechanisms": ["Linear_and_Chebyshev_Scalarization"],
        "objectives": ["Helpfulness_and_Capability", "Safety_and_Harmlessness"],
        "pathologies": ["Likelihood_Displacement_and_Gradient_Conflict"],
        "survey_section": "Sec1_Foundations_and_Taxonomies",
    },
    "Gao2023scaling": {
        "dual_role": "MOO_for_LLM",
        "primary_space": "S1_Parameter_Gradient_Space",
        "spaces": ["S1_Parameter_Gradient_Space"],
        "mechanisms": ["Conceptual_Survey_or_Benchmark"],
        "objectives": ["Helpfulness_and_Capability", "Safety_and_Harmlessness"],
        "pathologies": ["Scalar_Collapse_and_Linear_Limits"],
        "survey_section": "Sec1_Foundations_and_Taxonomies",
    },
    "Sardana2024beyond": {
        "dual_role": "MOO_for_LLM",
        "primary_space": "S5_System_Hardware_Space",
        "spaces": ["S1_Parameter_Gradient_Space", "S5_System_Hardware_Space"],
        "mechanisms": ["Conceptual_Survey_or_Benchmark"],
        "objectives": ["Helpfulness_and_Capability", "Cost_and_Compute_Efficiency"],
        "pathologies": ["Context_Bloat_and_Cost_Latency_Skew"],
        "survey_section": "Sec1_Foundations_and_Taxonomies",
    },
    "Snell2025scaling": {
        "dual_role": "MOO_for_LLM",
        "primary_space": "S3_Token_Trajectory_Space",
        "spaces": ["S3_Token_Trajectory_Space"],
        "mechanisms": ["Decoding_and_TestTime_Search"],
        "objectives": ["Helpfulness_and_Capability", "Cost_and_Compute_Efficiency"],
        "pathologies": ["Context_Bloat_and_Cost_Latency_Skew"],
        "survey_section": "Sec4_Decoding_and_Trajectory_Control",
    },
    "Sorensen2024roadmap": {
        "dual_role": "MOO_for_LLM",
        "primary_space": "S1_Parameter_Gradient_Space",
        "spaces": ["S1_Parameter_Gradient_Space"],
        "mechanisms": ["Conceptual_Survey_or_Benchmark"],
        "objectives": ["Personalization_and_Pluralism", "Privacy_and_Fairness"],
        "pathologies": ["Pluralistic_Tyranny_and_Preference_Drift"],
        "survey_section": "Sec1_Foundations_and_Taxonomies",
    },
}

SPACE_SHORT = {
    "S1_Parameter_Gradient_Space": "S1: Parameter & Gradient",
    "S2_Weight_Manifold_Space": "S2: Weight Manifold",
    "S3_Token_Trajectory_Space": "S3: Token Trajectory",
    "S4_Context_Workflow_Space": "S4: Context & Workflow",
    "S5_System_Hardware_Space": "S5: System & Hardware",
    "S6_Combinatorial_Design_Space": "S6: Combinatorial Design",
}

MECH_SHORT = {
    "Linear_and_Chebyshev_Scalarization": "Scalarization",
    "Gradient_Conflict_and_MGDA": "Gradient / MGDA",
    "Hypernetwork_and_Preference_Conditioning": "Conditional / Hypernet",
    "Pareto_Set_Learning_and_Bayesian_BO": "PSL / Bayesian Opt",
    "Evolutionary_and_Population_MOEA": "Evolutionary / MOEA",
    "Weight_Interpolation_and_Model_Merging": "Model Merging",
    "Decoding_and_TestTime_Search": "Decoding / Search",
    "System_Scheduling_and_Compression": "Compression / Serving",
    "Conceptual_Survey_or_Benchmark": "Survey / Benchmark",
}

OBJ_SHORT = {
    "Helpfulness_and_Capability": "Capability",
    "Safety_and_Harmlessness": "Safety",
    "Honesty_and_Factuality": "Factuality",
    "Personalization_and_Pluralism": "Pluralism",
    "Privacy_and_Fairness": "Privacy & Fairness",
    "Latency_and_Throughput": "Latency & Throughput",
    "Memory_and_Model_Footprint": "Memory Footprint",
    "Cost_and_Compute_Efficiency": "Compute & Cost",
    "Energy_and_Carbon_Sustainability": "Energy & Carbon",
    "Solution_Diversity_and_Hypervolume": "Pareto Diversity & HV",
    "Conciseness_and_Format": "Conciseness",
}

PATH_SHORT = {
    "Scalar_Collapse_and_Linear_Limits": "Scalar Collapse",
    "Likelihood_Displacement_and_Gradient_Conflict": "Gradient Conflict",
    "Emergent_Misalignment_and_Safety_Erosion": "Safety Erosion",
    "Pluralistic_Tyranny_and_Preference_Drift": "Preference Drift",
    "Compression_Phase_Transitions_and_Pareto_Cliffs": "Compression Cliffs",
    "Context_Bloat_and_Cost_Latency_Skew": "Context & Latency Skew",
    "Combinatorial_Intractability_and_Eval_Bottleneck": "Eval Bottleneck",
}

SUBSEC_TAXONOMY = [
    ("1. Foundations, Scaling Laws & Related Surveys", [
        ("1.1 Classical Pareto Foundations & Lifecycle Trade-Offs", "subsec:1.1"),
        ("1.2 Related Surveys", "subsec:1.2"),
    ]),
    ("2. Parameter-Driven Optimization", [
        ("2.1 Scalarized & Constrained Preference Optimization", "subsec:2.1"),
        ("2.2 Gradient Conflict Resolution & Continual Alignment", "subsec:2.2"),
        ("2.3 Conditional Adaptation & Model Composition", "subsec:2.3"),
    ]),
    ("3. Inference-Time Control & Workflow Optimization", [
        ("3.1 Generation Trajectory & Decoding Optimization", "subsec:3.1"),
        ("3.2 Context Representation & Retrieval Optimization", "subsec:3.2"),
        ("3.3 Instruction & Agentic Workflow Optimization", "subsec:3.3"),
    ]),
    ("4. System & Serving Infrastructure Optimization", [
        ("4.1 Model Compression & KV-Cache Management", "subsec:4.1"),
        ("4.2 Serving Scheduling, Routing & Hardware Co-Design", "subsec:4.2"),
    ]),
    ("5. Evaluation Methodologies & Benchmark Suites", [
        ("5.1 Pareto Indicators & Judge Reliability", "subsec:5.1"),
        ("5.2 Domain Evaluation Suites", "subsec:5.2"),
    ]),
    ("6. Real-World Applications", [
        ("6.1 Healthcare & Biomedical Discovery", "subsec:6.1"),
        ("6.2 Scientific Reasoning & Engineering Design", "subsec:6.2"),
        ("6.3 Networked Infrastructure & Sustainable Systems", "subsec:6.3"),
        ("6.4 Operational Planning & Socio-Technical Services", "subsec:6.4"),
    ]),
]

KG_SEC_FALLBACK = {
    "Sec1_Foundations_and_Taxonomies": "1.1 Classical Pareto Foundations & Lifecycle Trade-Offs",
    "Sec2_Alignment_and_Parameter_Space": "2.1 Scalarized & Constrained Preference Optimization",
    "Sec3_Weight_Manifold_and_Merging": "2.3 Conditional Adaptation & Model Composition",
    "Sec4_Decoding_and_Trajectory_Control": "3.1 Generation Trajectory & Decoding Optimization",
    "Sec5_Context_Prompt_and_Agent_Workflows": "3.3 Instruction & Agentic Workflow Optimization",
    "Sec6_Systems_Compression_and_Serving": "4.2 Serving Scheduling, Routing & Hardware Co-Design",
    "Sec7_Dual_Role_LLM_for_MOO_and_CoEvolution": "3.3 Instruction & Agentic Workflow Optimization",
}

TEX_SUBSEC_MAP = {
    "sec:intro": "1.1 Classical Pareto Foundations & Lifecycle Trade-Offs",
    "sec:foundations-moo": "1.1 Classical Pareto Foundations & Lifecycle Trade-Offs",
    "sec:foundations-lifecycle": "1.1 Classical Pareto Foundations & Lifecycle Trade-Offs",
    "sec:models": "2.1 Scalarized & Constrained Preference Optimization",
    "sec:models-scalar": "2.1 Scalarized & Constrained Preference Optimization",
    "sec:models-gradient": "2.2 Gradient Conflict Resolution & Continual Alignment",
    "sec:models-hyper": "2.3 Conditional Adaptation & Model Composition",
    "sec:inference": "3.1 Generation Trajectory & Decoding Optimization",
    "sec:decoding": "3.1 Generation Trajectory & Decoding Optimization",
    "sec:context-rag": "3.2 Context Representation & Retrieval Optimization",
    "sec:prompt-agent": "3.3 Instruction & Agentic Workflow Optimization",
    "sec:systems": "4.1 Model Compression & KV-Cache Management",
    "sec:systems-compression": "4.1 Model Compression & KV-Cache Management",
    "sec:systems-serving": "4.2 Serving Scheduling, Routing & Hardware Co-Design",
    "sec:eval": "5.1 Pareto Indicators & Judge Reliability",
    "subsec:eval-methods": "5.1 Pareto Indicators & Judge Reliability",
    "subsec:eval-benchmarks": "5.2 Domain Evaluation Suites",
    "sec:applications": "6.1 Healthcare & Biomedical Discovery",
    "subsec:app-healthcare": "6.1 Healthcare & Biomedical Discovery",
    "subsec:app-science": "6.2 Scientific Reasoning & Engineering Design",
    "subsec:app-cloud": "6.3 Networked Infrastructure & Sustainable Systems",
    "subsec:app-ops": "6.4 Operational Planning & Socio-Technical Services",
}


def clean_text(val: str) -> str:
    """Strip remaining LaTeX artifacts while preserving clean Unicode text."""
    if not val:
        return ""
    s = val.replace("--", "–")
    s = re.sub(r"\\href\{([^}]*)\}\{([^}]*)\}", r"\2", s)
    s = re.sub(r"\\url\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\([&%$#_])", r"\1", s)
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_raw_bibtex(bib_path: Path) -> dict[str, str]:
    """Extract raw @type{key, ...} chunks verbatim for 1-click Copy BibTeX."""
    text = bib_path.read_text(encoding="utf-8", errors="replace")
    positions = [m.start() for m in re.finditer(r"^@", text, re.MULTILINE)]
    out: dict[str, str] = {}
    for i, start in enumerate(positions):
        end = positions[i + 1] if i + 1 < len(positions) else len(text)
        chunk = text[start:end].strip()
        m = re.match(r"@\w+\s*[{(]\s*([^,\s]+)\s*,", chunk)
        if m:
            # Strip abstract field from raw bibtex to keep copy snippets crisp & compact
            compact_bib = re.sub(r",?\s*abstract\s*=\s*\{.*?\}(?=\s*,?\s*\n|\s*\})", "", chunk, flags=re.DOTALL | re.IGNORECASE)
            out[m.group(1)] = compact_bib.strip()
    return out


def resolve_paper_url(entry: dict[str, Any]) -> str:
    """Return best verifiable URL for a paper entry."""
    url = (entry.get("url") or "").strip()
    doi = (entry.get("doi") or "").strip()
    if url.startswith("http"):
        return url
    if doi:
        if doi.startswith("http"):
            return doi
        return f"https://doi.org/{doi}"
    eprint = (entry.get("eprint") or "").strip()
    if eprint:
        return f"https://arxiv.org/abs/{eprint}"
    for field in ("journal", "booktitle", "note", "howpublished"):
        v = entry.get(field, "") or ""
        m = re.search(r"arXiv[:\s/]+(\d{4}\.\d{4,5})", v, re.IGNORECASE)
        if m:
            return f"https://arxiv.org/abs/{m.group(1)}"
    title = clean_text(entry.get("title", ""))
    return f"https://scholar.google.com/scholar?q={quote_plus(title)}"


def format_authors_short(author_str: str) -> str:
    """Format 'Last, First and ...' into readable 'First Last et al.'."""
    raw = clean_text(author_str)
    if not raw:
        return "Unknown"
    parts = [p.strip() for p in re.split(r"\s+and\s+", raw) if p.strip() and p.strip().lower() != "others"]
    if not parts:
        return "Unknown"

    def fmt_one(name: str) -> str:
        if "," in name:
            last, first = [x.strip() for x in name.split(",", 1)]
            return f"{first} {last}".strip()
        return name

    first_fmt = fmt_one(parts[0])
    has_others = " and others" in raw.lower()
    if len(parts) == 1 and not has_others:
        return first_fmt
    if len(parts) == 2 and not has_others:
        return f"{first_fmt} and {fmt_one(parts[1])}"
    return f"{first_fmt} et al."


def format_venue(entry: dict[str, Any]) -> str:
    """Extract clean concise venue label."""
    for field in ("booktitle", "journal"):
        v = clean_text(entry.get(field, "") or "")
        if v:
            low = v.lower()
            if "arxiv" in low or "corr" in low:
                return "arXiv"
            if "acm comput. surv" in low or "computing surveys" in low:
                return "ACM CSUR"
            if "neurips" in low or "neural information processing" in low:
                return "NeurIPS"
            if "icml" in low or "international conference on machine learning" in low:
                return "ICML"
            if "iclr" in low or "learning representations" in low:
                return "ICLR"
            if "acl" in low and "naacl" not in low and "emnlp" not in low:
                return "ACL"
            if "emnlp" in low:
                return "EMNLP"
            if "naacl" in low:
                return "NAACL"
            if "aaai" in low:
                return "AAAI"
            if "ieee trans. evol" in low:
                return "IEEE TEVC"
            if "osdi" in low:
                return "OSDI"
            if "sosp" in low:
                return "SOSP"
            if "asplos" in low:
                return "ASPLOS"
            return v[:42] + ("…" if len(v) > 42 else "")
    return entry.get("entry_type", "misc").capitalize()


def parse_tex_placements(tex_path: Path) -> tuple[dict[str, str], set[str]]:
    """Map each cite key to its primary prose subsection and collect benchmark-cited keys."""
    lines = tex_path.read_text(encoding="utf-8", errors="replace").splitlines()
    prose_subsec: dict[str, str] = {}
    table_subsec: dict[str, str] = {}
    bench_keys: set[str] = set()

    cur_label = "sec:intro"
    in_table = False
    cur_para = ""

    for line in lines:
        s = line.strip()
        if re.search(r"\\begin\{table\*?\}", s):
            in_table = True
        m_lbl = re.match(r"\\label\{(sec:[^}]+|subsec:[^}]+)\}", s)
        if m_lbl and m_lbl.group(1) in TEX_SUBSEC_MAP:
            cur_label = m_lbl.group(1)
            cur_para = ""
        m_para = re.match(r"\\paragraph\{([^}]+)\}", s)
        if m_para:
            cur_para = m_para.group(1).lower()

        target = TEX_SUBSEC_MAP.get(cur_label, "1.1 Classical Pareto Foundations & Lifecycle Trade-Offs")
        if cur_label == "sec:intro" and "related surveys" in cur_para:
            target = "1.2 Related Surveys"

        for m_c in re.finditer(r"\\cite\{([^}]+)\}", line):
            keys = [k.strip() for k in m_c.group(1).split(",") if k.strip()]
            for k in keys:
                if in_table:
                    table_subsec.setdefault(k, target)
                    if cur_label == "subsec:eval-benchmarks":
                        bench_keys.add(k)
                else:
                    if cur_label == "subsec:eval-benchmarks":
                        bench_keys.add(k)
                    if k not in prose_subsec:
                        # If first seen in eval-benchmarks, still prefer domain/tech section later unless purely eval
                        prose_subsec[k] = target

        if re.search(r"\\end\{table\*?\}", s):
            in_table = False

    # Prefer non-eval primary technical section in prose; fallback to table_subsec
    final_map: dict[str, str] = {}
    for k in set(prose_subsec) | set(table_subsec):
        final_map[k] = prose_subsec.get(k) or table_subsec[k]
    return final_map, bench_keys


def main() -> None:
    bib_entries = {e["cite_key"]: e for e in parse_bibtex(str(ROOT / "mybib.bib"))}
    raw_bib_map = extract_raw_bibtex(ROOT / "mybib.bib")
    kg = json.loads((ROOT / "moo_llm_kg.json").read_text(encoding="utf-8"))
    tex_map, bench_keys = parse_tex_placements(ROOT / "acmmanuscript.tex")

    paper_nodes_by_key = {n["label"]: n for n in kg["nodes"] if n.get("type") == "Paper"}

    # Enrich 5 missing foundational papers into KG
    new_edges: list[dict[str, Any]] = []
    for key, attrs in ENRICHED_FIVE.items():
        if key in paper_nodes_by_key or key not in bib_entries:
            continue
        be = bib_entries[key]
        node = {
            "id": f"Paper:{key}",
            "type": "Paper",
            "label": key,
            "entry_type": be.get("entry_type", "article"),
            "title": clean_text(be.get("title", key)),
            "author": clean_text(be.get("author", "")),
            "year": str(be.get("year", "2024")),
            "venue": format_venue(be),
            "has_abstract": bool(be.get("abstract")),
            "dual_role": attrs["dual_role"],
            "primary_space": attrs["primary_space"],
            "spaces": attrs["spaces"],
            "mechanisms": attrs["mechanisms"],
            "objectives": attrs["objectives"],
            "pathologies": attrs["pathologies"],
            "survey_section": attrs["survey_section"],
            "abstract": clean_text(be.get("abstract", "")),
        }
        kg["nodes"].append(node)
        paper_nodes_by_key[key] = node
        new_edges.append({"source": node["id"], "target": f"Role:{attrs['dual_role']}", "relation": "HAS_ROLE"})
        for sp in attrs["spaces"]:
            new_edges.append({"source": node["id"], "target": f"Space:{sp}", "relation": "OPERATES_IN_SPACE", "is_primary": sp == attrs["primary_space"]})
        for mc in attrs["mechanisms"]:
            new_edges.append({"source": node["id"], "target": f"Mech:{mc}", "relation": "USES_MECHANISM"})
        for ob in attrs["objectives"]:
            new_edges.append({"source": node["id"], "target": f"Obj:{ob}", "relation": "OPTIMIZES_OBJECTIVE"})
        for pt in attrs["pathologies"]:
            new_edges.append({"source": node["id"], "target": f"Path:{pt}", "relation": "ADDRESSES_PATHOLOGY"})
        new_edges.append({"source": node["id"], "target": f"Sec:{attrs['survey_section']}", "relation": "BELONGS_TO_SECTION"})

    kg["edges"].extend(new_edges)

    # Enrich ALL 207 paper nodes with url, venue_clean, author_short, bibtex, taxonomy_subsection
    subsec_papers: dict[str, list[dict[str, Any]]] = defaultdict(list)
    eval_only_keys = {"Vendrow2025do", "2025yinyang"}
    for key, be in bib_entries.items():
        node = paper_nodes_by_key[key]
        node["title"] = clean_text(be.get("title") or node.get("title", key))
        node["author"] = clean_text(be.get("author") or node.get("author", ""))
        node["author_short"] = format_authors_short(be.get("author", ""))
        node["year"] = str(be.get("year") or node.get("year", ""))
        node["venue"] = format_venue(be)
        node["url"] = resolve_paper_url(be)
        node["abstract"] = clean_text(be.get("abstract") or node.get("abstract", ""))
        node["bibtex"] = raw_bib_map.get(key, "")
        subsec = tex_map.get(key) or KG_SEC_FALLBACK.get(node.get("survey_section", ""), "1.1 Classical Pareto Foundations & Lifecycle Trade-Offs")
        if key in ("Bai2022training", "Gao2023scaling", "Sardana2024beyond", "Sorensen2024roadmap", "996017", "4358754", "Vaswani2017attention", "Brown2020language", "Lewis2020retrieval", "Hu2021lora", "Ouyang2022training", "Rafailov2023direct", "Xiao2025densing", "Liu2026scaling", "Irie2025overcoming", "DonYehiya2025future", "Kamp2025explanation", "Betley2026training"):
            subsec = "1.1 Classical Pareto Foundations & Lifecycle Trade-Offs"
        if key in ("CSUR5", "CSUR6", "CSUR7", "CSUR8", "CUSR1", "CUSR2", "CUSR3", "CUSR4", "Kirk2024personalizing", "Gan2026beyond", "Zhang2025a", "Ros2025large", "Liu2026llm4design", "Chergui2025a", "Dantas2025a"):
            subsec = "1.2 Related Surveys"
        if key in eval_only_keys:
            subsec = "5.1 Pareto Indicators & Judge Reliability"
        elif key in ("NatureComputSci2025rise", "Liu2024language", "Gonzlez2026cost", "Joshi2025comparative"):
            subsec = "5.2 Domain Evaluation Suites"
        node["taxonomy_subsection"] = subsec
        subsec_papers[subsec].append(node)

    kg["metadata"]["total_papers"] = len(bib_entries)
    kg["metadata"]["total_nodes"] = len(kg["nodes"])
    kg["metadata"]["total_edges"] = len(kg["edges"])
    kg["metadata"]["source_survey"] = "Multiobjective optimization for Large language models, A survey (ACM CSUR)"

    # Save enriched JSON
    data_json = json.dumps(kg, ensure_ascii=False, indent=2)
    (REPO / "data" / "moo_llm_kg_207.json").write_text(data_json, encoding="utf-8")

    # Save full JS for standalone GitHub Pages / offline browser
    js_payload = json.dumps(kg, ensure_ascii=False).replace("</", "<\\/")
    (REPO / "docs" / "kg_data.js").write_text(f"window.MOO_LLM_KG = {js_payload};\n", encoding="utf-8")

    # Save compact JS for Antigravity inline Generative UI artifact (only essential UI fields so HTML remains lightweight)
    compact_nodes = []
    for n in kg["nodes"]:
        if n.get("type") == "Paper":
            abs_txt = n.get("abstract", "")
            cn = {
                "id": n["id"],
                "type": "Paper",
                "label": n["label"],
                "title": n.get("title", ""),
                "author_short": n.get("author_short", ""),
                "year": n.get("year", ""),
                "venue": n.get("venue", ""),
                "url": n.get("url", ""),
                "dual_role": n.get("dual_role", ""),
                "primary_space": n.get("primary_space", ""),
                "spaces": n.get("spaces", []),
                "mechanisms": n.get("mechanisms", []),
                "objectives": n.get("objectives", []),
                "pathologies": n.get("pathologies", []),
                "survey_section": n.get("survey_section", ""),
                "taxonomy_subsection": n.get("taxonomy_subsection", ""),
                "summary": (abs_txt[:140] + "…") if len(abs_txt) > 140 else abs_txt,
            }
        else:
            cn = {
                "id": n["id"],
                "type": n["type"],
                "label": n["label"],
                "description": n.get("description", ""),
            }
        compact_nodes.append(cn)
    compact_edges = []
    for e in kg["edges"]:
        ce = {"source": e["source"], "target": e["target"], "relation": e["relation"]}
        if "score" in e:
            ce["score"] = e["score"]
        if "reason" in e:
            ce["reason"] = e["reason"]
        if e.get("is_primary"):
            ce["is_primary"] = True
        compact_edges.append(ce)
    compact_kg = {
        "metadata": {
            "total_papers": kg["metadata"]["total_papers"],
            "total_nodes": kg["metadata"]["total_nodes"],
            "total_edges": kg["metadata"]["total_edges"],
        },
        "nodes": compact_nodes,
        "edges": compact_edges,
    }
    compact_js = json.dumps(compact_kg, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    SCRATCH.mkdir(parents=True, exist_ok=True)
    (SCRATCH / "compact_kg.js").write_text(f"const KG_DATA = {compact_js};\n", encoding="utf-8")

    # Build Awesome README.md
    sec_counts = {sec_title: sum(len(subsec_papers[sub]) for sub, _ in subs) for sec_title, subs in SUBSEC_TAXONOMY}
    lines: list[str] = []
    lines.append("<div align=\"center\">\n")
    lines.append("# Awesome Multi-Objective Optimization for Large Language Models (MOO-for-LLMs)\n")
    lines.append(f"[![Survey](https://img.shields.io/badge/Survey-ACM%20CSUR-0f766e?style=flat-square)](https://dl.acm.org/) "
                 f"[![Papers](https://img.shields.io/badge/Curated%20Papers-{len(bib_entries)}-2563eb?style=flat-square)](#table-of-contents) "
                 f"[![Knowledge%20Graph](https://img.shields.io/badge/Knowledge%20Graph-{len(kg['nodes'])}%20Nodes%20%7C%20{len(kg['edges'])}%20Edges-7c3aed?style=flat-square)](./docs/index.html) "
                 f"[![License](https://img.shields.io/badge/License-MIT-f59e0b?style=flat-square)](./LICENSE)\n")
    lines.append("**Official curated literature collection & interactive Knowledge Graph companion for our ACM Computing Surveys article:**  ")
    lines.append("*\"Multiobjective Optimization for Large Language Models: A Survey\"*\n")
    lines.append("[![Explore Dynamic Knowledge Graph](https://img.shields.io/badge/%F0%9F%8C%90%20Launch%20Interactive%20Knowledge%20Graph%20Web-1e293b?style=for-the-badge)](./docs/index.html)\n")
    lines.append("</div>\n")
    lines.append("---\n")
    lines.append("## Highlights & Companion Explorer\n")
    lines.append("- **207 Curated Studies (2002–2026)**: Complete, BibTeX-verified coverage across alignment, parameter merging, decoding control, retrieval/agentic workflows, model compression, disaggregated serving, Pareto evaluation, and domain deployments.")
    lines.append(f"- **Unified Three-Tier & Six-Space Taxonomy**: Bridges offline parameter tuning ($S_1$–$S_2$), runtime control & workflows ($S_3$–$S_4$), serving infrastructure ($S_5$), and LLM-steered combinatorial design ($S_6$).")
    lines.append(f"- **Dynamic Knowledge Graph Web (`docs/index.html`)**: Interactive browser-based explorer spanning **{len(kg['nodes'])} nodes** and **{len(kg['edges'])} typed relations** (`OPERATES_IN_SPACE`, `USES_MECHANISM`, `OPTIMIZES_OBJECTIVE`, `ADDRESSES_PATHOLOGY`, `CONFLICTS_WITH`, `SEMANTICALLY_SIMILAR_TO`). Works directly via local `file://` or GitHub Pages with zero external runtime dependencies.\n")
    lines.append("### Quick Start: Launch the Dynamic Knowledge Graph\n")
    lines.append("```bash\n# Option 1: Open directly in any modern browser\nstart docs/index.html   # Windows\nopen docs/index.html    # macOS\n\n# Option 2: Serve locally via Python\npython -m http.server 8080 --directory docs\n# Visit http://localhost:8080\n```\n")
    lines.append("## Survey Architecture & Visual Overview\n")
    lines.append("<div align=\"center\">\n  <img src=\"./assets/fig1_organization.png\" width=\"95%\" alt=\"Survey Organization\">\n  <p><em>Figure 1: Overall survey architecture across foundations, three optimization tiers, evaluation, applications, and open directions.</em></p>\n</div>\n")
    lines.append("<details>\n<summary><strong>Click to view Tier Diagrams (Figures 2–4: Parameter-Driven, Runtime Workflow &amp; System Serving)</strong></summary>\n<br/>\n<div align=\"center\">\n  <img src=\"./assets/fig2_parameter_driven.png\" width=\"92%\" alt=\"Parameter-Driven MOO\"><br/>\n  <em>Figure 2: Parameter-driven MOO workflow spanning signal acquisition, gradient/scalarization solvers, and Pareto synthesis.</em><br/><br/>\n  <img src=\"./assets/fig3_inference_workflow.png\" width=\"92%\" alt=\"Inference-Time Control and Workflow MOO\"><br/>\n  <em>Figure 3: Closed-loop runtime architecture across decoding control, context/RAG compression, and workflow search.</em><br/><br/>\n  <img src=\"./assets/fig4_system_serving.png\" width=\"92%\" alt=\"System and Serving Infrastructure MOO\"><br/>\n  <em>Figure 4: Cross-layer system stack covering compression, KV-cache management, disaggregated serving, and carbon accounting.</em>\n</div>\n</details>\n")

    # Table of Contents
    lines.append("## Table of Contents\n")
    lines.append("| Section | Subsection Focus | Papers |")
    lines.append("| :--- | :--- | :---: |")
    eval_52_count = len({p["label"] for p in (subsec_papers["5.2 Domain Evaluation Suites"] + [paper_nodes_by_key[k] for k in bench_keys if k in paper_nodes_by_key])})
    for sec_title, subs in SUBSEC_TAXONOMY:
        sec_anchor = re.sub(r"[^a-z0-9\s-]", "", sec_title.lower()).strip().replace(" ", "-")
        sub_items = []
        for sub_title, _ in subs:
            sub_anchor = re.sub(r"[^a-z0-9\s-]", "", sub_title.lower()).strip().replace(" ", "-")
            cnt = eval_52_count if sub_title == "5.2 Domain Evaluation Suites" else len(subsec_papers[sub_title])
            sub_items.append(f"[{sub_title}](#{sub_anchor}) ({cnt})")
        sub_links = " · ".join(sub_items)
        sec_display_cnt = (len(subsec_papers["5.1 Pareto Indicators & Judge Reliability"]) + eval_52_count) if sec_title.startswith("5.") else sec_counts[sec_title]
        lines.append(f"| **[{sec_title}](#{sec_anchor})** | {sub_links} | **{sec_display_cnt}** |")
    lines.append("")

    # Papers rendered per section/subsection
    for sec_title, subs in SUBSEC_TAXONOMY:
        lines.append(f"## {sec_title}\n")
        for sub_title, _ in subs:
            if sub_title == "5.2 Domain Evaluation Suites":
                plist = sorted(
                    list({p["label"]: p for p in (subsec_papers[sub_title] + [paper_nodes_by_key[k] for k in bench_keys if k in paper_nodes_by_key])}.values()),
                    key=lambda x: (-int(x.get("year") or 0), x.get("title", "").lower()),
                )
                lines.append(f"### {sub_title} ({len(plist)} benchmark & suite papers)\n")
            else:
                plist = sorted(subsec_papers[sub_title], key=lambda x: (-int(x.get("year") or 0), x.get("title", "").lower()))
                lines.append(f"### {sub_title} ({len(plist)} papers)\n")
            for p in plist:
                yr = p.get("year", "n.d.")
                vn = p.get("venue", "Paper")
                title = p.get("title", p["label"])
                auth = p.get("author_short", "")
                url = p.get("url", "#")
                sp = SPACE_SHORT.get(p.get("primary_space", ""), p.get("primary_space", ""))
                mc = ", ".join(MECH_SHORT.get(m, m) for m in (p.get("mechanisms") or [])[:2])
                obs = ", ".join(OBJ_SHORT.get(o, o) for o in (p.get("objectives") or [])[:3])
                lines.append(
                    f"- **[{yr} | {vn}]** **{title}** — *{auth}* "
                    f"[[Paper]]({url}) · `{sp}` · `{mc}` · *{obs}*"
                )
            lines.append("")

    lines.append("## Citation\n")
    lines.append("```bibtex\n@article{moo_llm_csur_2026,\n  title={Multiobjective Optimization for Large Language Models: A Survey},\n  journal={ACM Computing Surveys},\n  year={2026},\n  note={Companion repository and dynamic knowledge graph explorer}\n}\n```\n")
    lines.append("## Contributing & License\n")
    lines.append("Contributions, new MOO-for-LLM benchmarks, and PRs are welcome! Please open an issue or pull request with BibTeX metadata and Decision Space tags (`S1`–`S6`).  \nReleased under the [MIT License](./LICENSE).\n")

    (REPO / "README.md").write_text("\n".join(lines), encoding="utf-8")
    (REPO / "LICENSE").write_text(
        "MIT License\n\nCopyright (c) 2026 MOO-for-LLMs Survey Authors\n\n"
        "Permission is hereby granted, free of charge, to any person obtaining a copy\n"
        "of this software and associated documentation files (the \"Software\"), to deal\n"
        "in the Software without restriction, including without limitation the rights\n"
        "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell\n"
        "copies of the Software, and to permit persons to whom the Software is\n"
        "furnished to do so, subject to the following conditions:\n\n"
        "The above copyright notice and this permission notice shall be included in all\n"
        "copies or substantial portions of the Software.\n\n"
        "THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\n"
        "IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\n"
        "FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\n"
        "AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\n"
        "LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\n"
        "OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\n"
        "SOFTWARE.\n",
        encoding="utf-8",
    )

    print(f"Built README.md, LICENSE, data/moo_llm_kg_207.json, docs/kg_data.js, and compact_kg.js")
    print(f"Totals -> Papers: {len(bib_entries)}, Nodes: {len(kg['nodes'])}, Edges: {len(kg['edges'])}")
    print(f"File sizes -> kg_data.js: {(REPO / 'docs' / 'kg_data.js').stat().st_size} B, compact_kg.js: {(SCRATCH / 'compact_kg.js').stat().st_size} B")


if __name__ == "__main__":
    main()
