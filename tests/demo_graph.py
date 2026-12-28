from pathlib import Path

from workflow.graph import build_graph


graph = build_graph()

mermaid = graph.get_graph().draw_mermaid()

output = Path("docs/architecture.mmd")

output.parent.mkdir(
    parents=True,
    exist_ok=True
)

output.write_text(
    mermaid,
    encoding="utf-8"
)

print(mermaid)

print("\nDiagramme sauvegardé :", output)