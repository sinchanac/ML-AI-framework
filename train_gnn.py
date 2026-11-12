"""Optional, reproducible GCN baseline for synthetic mechanism labels."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def availability_message() -> str:
    return "Install optional dependencies with: python -m pip install torch torch-geometric"


def main() -> None:
    try:
        import torch
        import torch.nn.functional as functional
        from sklearn.model_selection import train_test_split
        from torch_geometric.data import Data
        from torch_geometric.nn import GCNConv
    except ImportError:
        print(availability_message())
        return

    from graph.build_graph import load_soc_graph
    from ml.features import make_feature_table

    parser = argparse.ArgumentParser(description="Train an optional GCN comparison baseline.")
    parser.add_argument("--input", default="data/synthetic_soc.json")
    parser.add_argument("--epochs", type=int, default=200)
    parser.add_argument("--output", default="outputs/gnn_metrics.json")
    args = parser.parse_args()
    if not Path(args.input).exists():
        raise FileNotFoundError("Generate synthetic data first: python main.py --nodes 300")

    torch.manual_seed(42)
    graph = load_soc_graph(args.input)
    features, labels = make_feature_table(graph)
    node_ids = list(graph.nodes)
    class_names = sorted(labels.unique())
    class_to_id = {name: index for index, name in enumerate(class_names)}
    edge_index = torch.tensor([[node_ids.index(source), node_ids.index(target)] for source, target in graph.edges], dtype=torch.long).t().contiguous()
    data = Data(x=torch.tensor(features.to_numpy(), dtype=torch.float), edge_index=edge_index,
                y=torch.tensor([class_to_id[label] for label in labels], dtype=torch.long))
    indices = list(range(len(node_ids)))
    train_indices, test_indices = train_test_split(indices, test_size=0.25, random_state=42, stratify=labels)
    data.train_mask = torch.zeros(len(node_ids), dtype=torch.bool); data.train_mask[train_indices] = True
    data.test_mask = torch.zeros(len(node_ids), dtype=torch.bool); data.test_mask[test_indices] = True

    class GCN(torch.nn.Module):
        def __init__(self):
            super().__init__(); self.gcn1 = GCNConv(data.num_features, 32); self.gcn2 = GCNConv(32, len(class_names))
        def forward(self):
            return self.gcn2(functional.dropout(functional.relu(self.gcn1(data.x, data.edge_index)), p=0.3, training=self.training), data.edge_index)

    model = GCN()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01, weight_decay=5e-4)
    for _ in range(args.epochs):
        model.train(); optimizer.zero_grad(); logits = model(); loss = functional.cross_entropy(logits[data.train_mask], data.y[data.train_mask]); loss.backward(); optimizer.step()
    model.eval()
    with torch.no_grad():
        prediction = model().argmax(dim=1)
        accuracy = float((prediction[data.test_mask] == data.y[data.test_mask]).float().mean())
    result = {"model": "GCN", "test_accuracy": round(accuracy, 4), "epochs": args.epochs,
              "classes": class_names, "warning": "Synthetic-label baseline only; compare against held-out whole-graph evaluation before drawing conclusions."}
    output = Path(args.output); output.parent.mkdir(parents=True, exist_ok=True); output.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
