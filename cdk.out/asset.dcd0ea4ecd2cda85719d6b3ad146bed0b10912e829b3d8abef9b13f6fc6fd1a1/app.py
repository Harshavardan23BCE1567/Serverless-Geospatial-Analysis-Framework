import json
import os
import time
from typing import Dict, Any

OUTPUT_BUCKET = os.environ["OUTPUT_BUCKET"]


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    # Simulate a tiny pure-Python geospatial-like computation per item
    dataset_id = event.get("datasetId", "unknown")
    tile = int(event.get("tile", 0))

    # Trivial calculation to keep runtime tiny
    bbox = _tile_to_bbox(tile)
    area = _bbox_area(bbox)
    time.sleep(0.05)

    return {
        "datasetId": dataset_id,
        "tile": tile,
        "bbox": bbox,
        "area": area,
        "status": "ok",
    }


def _tile_to_bbox(tile: int):
    # Deterministic pseudo bbox for demo: [minx, miny, maxx, maxy]
    base = 0.001 * (tile + 1)
    return [base, base, base + 0.001, base + 0.001]


def _bbox_area(bbox):
    minx, miny, maxx, maxy = bbox
    return max(0.0, (maxx - minx) * (maxy - miny))

