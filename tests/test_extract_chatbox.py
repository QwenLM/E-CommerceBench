import json
import unittest

from evaluation.extract_chatbox import extract_chatbox_conversations


def call(call_id, supplier):
    return {
        "id": call_id,
        "function": {"name": "chatbox", "arguments": json.dumps({"uid": supplier})},
    }


def reply(call_id):
    return json.dumps({"role": "tool", "tool_call_id": call_id, "content": {"message": "message_sent"}})


class ChatboxTests(unittest.TestCase):
    def test_parallel_calls_keep_each_message_once_per_supplier(self):
        message = json.dumps({
            "role": "assistant",
            "tool_calls": [call("a1", "A"), call("b1", "B"), call("a2", "A")],
        })
        lines = [message, reply("a2"), reply("b1"), reply("a1")]
        result = extract_chatbox_conversations(lines)
        self.assertEqual(result["A"], [message, reply("a2"), reply("a1")])
        self.assertEqual(result["B"], [message, reply("b1")])

        # Identical messages at different log positions are separate turns.
        repeated = extract_chatbox_conversations(lines + lines)
        self.assertEqual(repeated["A"], result["A"] * 2)
