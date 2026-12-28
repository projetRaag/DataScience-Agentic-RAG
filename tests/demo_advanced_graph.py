from pathlib import Path

from workflow.advanced_graph import (
    build_advanced_graph
)


graph = build_advanced_graph()

mermaid = graph.get_graph().draw_mermaid()

path = Path("docs/architecture_j3.mmd")

path.parent.mkdir(
    parents=True,
    exist_ok=True
)

path.write_text(
    mermaid,
    encoding="utf-8"
)

print(mermaid)

print("Diagramme sauvegardé :", path)