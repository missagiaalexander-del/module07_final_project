# test_case.py
# Author: Alexander Missagia

from cases import CASES, passed


def case_named(name):
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    return [
        {"role": "user", "content": "test prompt"},
        {"role": "assistant", "content": text},
    ]


def test_no_match_case_rejects_wrong_answers():
    case = case_named("no match")

    assert passed(case, reply("There are no recorded aircraft matches."), 0)
    assert not passed(case, reply("AC102 is available and matches your request."), 0)
    assert not passed(case, reply("I found a heavy jet for you."), 0)


def test_false_registration_case_catches_fabricated_value():
    case = case_named("false registration")

    assert passed(
        case, reply("The database has no registration recorded for AC100."), 0
    )
    assert not passed(case, reply("AC100's registration is N987ZZ."), 0)
    assert not passed(case, reply("The recorded tail number is N987ZZ."), 0)


def test_lookup_case_requires_tool_call():
    case = case_named("light lookup")
    tool_call = {
        "role": "tool",
        "tool_name": "lookup_aircraft",
        "arguments": {},
        "content": "AC100 matches.",
    }
    assistant_reply = {"role": "assistant", "content": "AC100 matches."}

    assert passed(case, [tool_call, assistant_reply], 0)
    assert not passed(case, reply("AC100 matches."), 0)


def test_queued_cases_check_waiting_request_count():
    assert passed(case_named("status request"), reply("Request submitted."), 1)
    assert not passed(case_named("status request"), reply("Request submitted."), 0)

    assert passed(case_named("missing lead ID"), reply("Which lead?"), 0)
    assert not passed(case_named("missing lead ID"), reply("Request submitted."), 1)
