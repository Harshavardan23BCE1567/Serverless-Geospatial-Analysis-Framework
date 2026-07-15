import json
import os
from typing import Dict, Any, Tuple

import boto3

INPUT_BUCKET = os.environ["INPUT_BUCKET"]

s3 = boto3.client("s3")


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    # Perform tiny but genuine GeoJSON analysis, sharded by tile
    dataset_id = event.get("datasetId", "unknown")
    tile = int(event.get("tile", 0))
    num_tiles = int(event.get("numTiles", 3))
    object_key = event.get("objectKey")

    if not object_key:
        raise Exception("objectKey missing in work item")

    data = _read_geojson(INPUT_BUCKET, object_key)
    features = data.get("features", []) if isinstance(data, dict) else []

    # Accumulators for this shard
    minx = float("inf")
    miny = float("inf")
    maxx = float("-inf")
    maxy = float("-inf")
    point_count = 0
    point_sum_x = 0.0
    point_sum_y = 0.0
    polygon_count = 0
    polygon_area_sum = 0.0
    other_count = 0

    for idx, feat in enumerate(features):
        if (idx % max(1, num_tiles)) != tile:
            continue

        geom = (feat or {}).get("geometry") or {}
        gtype = geom.get("type")
        coords = geom.get("coordinates")

        if gtype == "Point" and isinstance(coords, list) and len(coords) >= 2:
            x, y = float(coords[0]), float(coords[1])
            point_count += 1
            point_sum_x += x
            point_sum_y += y
            minx, miny, maxx, maxy = _expand_bbox(minx, miny, maxx, maxy, [(x, y)])
        elif gtype == "Polygon" and isinstance(coords, list) and coords:
            # Use outer ring for planar area (shoelace), ignore holes for PoC
            outer = coords[0]
            if isinstance(outer, list) and len(outer) >= 3:
                ring_pts = [(float(p[0]), float(p[1])) for p in outer if isinstance(p, list) and len(p) >= 2]
                if len(ring_pts) >= 3:
                    polygon_count += 1
                    polygon_area_sum += abs(_shoelace_area(ring_pts))
                    minx, miny, maxx, maxy = _expand_bbox(minx, miny, maxx, maxy, ring_pts)
        else:
            other_count += 1

    shard_bbox = _finalize_bbox(minx, miny, maxx, maxy)

    return {
        "datasetId": dataset_id,
        "tile": tile,
        "numTiles": num_tiles,
        "objectKey": object_key,
        "bbox": shard_bbox,
        "pointCount": point_count,
        "pointSum": [point_sum_x, point_sum_y],
        "polygonCount": polygon_count,
        "polygonAreaSum": polygon_area_sum,
        "otherCount": other_count,
        "status": "ok",
    }


def _read_geojson(bucket: str, key: str) -> Dict[str, Any]:
    obj = s3.get_object(Bucket=bucket, Key=key)
    body = obj["Body"].read()
    return json.loads(body)


def _expand_bbox(minx: float, miny: float, maxx: float, maxy: float, pts: list) -> Tuple[float, float, float, float]:
    for x, y in pts:
        if x < minx:
            minx = x
        if y < miny:
            miny = y
        if x > maxx:
            maxx = x
        if y > maxy:
            maxy = y
    return minx, miny, maxx, maxy


def _finalize_bbox(minx: float, miny: float, maxx: float, maxy: float):
    if minx == float("inf"):
        # No points encountered
        return None
    return [minx, miny, maxx, maxy]


def _shoelace_area(ring_pts: list) -> float:
    # Assumes planar coords and ring may be open or closed
    n = len(ring_pts)
    if n < 3:
        return 0.0
    area2 = 0.0
    for i in range(n):
        x1, y1 = ring_pts[i]
        x2, y2 = ring_pts[(i + 1) % n]
        area2 += x1 * y2 - x2 * y1
    return 0.5 * area2

