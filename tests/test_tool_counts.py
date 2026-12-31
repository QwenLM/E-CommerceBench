import json

from evaluation.plot_daily_balance import _jsonl_assistant_turns_and_tool_calls


def test_named_tool_results_are_not_calls(tmp_path):
    names = ["market_search", "supplier_search", "chatbox", "chatbox"]
    calls = [{"function": {"name": name}} for name in names]
    messages = [{"role": "assistant", "tool_calls": calls}]
    messages.extend({"role": "tool", "name": name, "content": "ok"} for name in names)
    log = tmp_path / "messages.jsonl"
    for separators in [(", ", ": "), (",", " : ")]:
        log.write_text("\n".join(json.dumps(m, separators=separators) for m in messages))
        turns, total, counts = _jsonl_assistant_turns_and_tool_calls(log)
        assert (turns, total) == (1, 4)
        assert counts["market_search_total"] == 1
        assert counts["supplier_search_total"] == 1
        assert counts["chatbox_total"] == 2
