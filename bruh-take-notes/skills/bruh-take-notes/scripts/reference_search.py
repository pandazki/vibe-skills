"""Portable, bounded search results for a reference study."""
import json
from pathlib import Path


def search_report(provider, catalog, host_query, job_query, items, access):
    return {"provider": provider, "catalog": catalog, "hostQuery": host_query,
            "jobQuery": job_query, "access": access, "results": [
                {"source": item["url"], "name": item["name"]} for item in items]}


def save_report(report, destination):
    if destination:
        if not report["jobQuery"]:
            raise ValueError("--save 需要 --job，分别搜索宿主名称和主要任务。")
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as output:
            json.dump(report, output, ensure_ascii=False, indent=2)
            output.write("\n")
