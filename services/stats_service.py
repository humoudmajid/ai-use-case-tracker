from repositories.stats_repository import get_stats


def get_stats_summary() -> dict:
    stats = get_stats()

    return {
        "total_time_saved": stats["total_time_saved"],
        "per_tool": [
            {
                "ai_tool": tool["ai_tool"],
                "use_case_count": tool["use_case_count"],
                "total_time_saved": tool["total_time_saved"],
            }
            for tool in stats["per_tool"]
        ]
    }
