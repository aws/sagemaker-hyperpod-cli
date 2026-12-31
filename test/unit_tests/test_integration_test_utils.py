import pytest

from test.integration_tests.utils import parse_json_line


def test_parse_json_line_skips_log_lines():
    output = (
        "[12/30/26 19:07:30] WARNING  No boto3 session provided.\n"
        '[{"generated_text": "a\\nb"}]\n'
        "SageMaker Python SDK telemetry not emitted!\n"
    )
    assert parse_json_line(output) == [{"generated_text": "a\nb"}]


def test_parse_json_line_returns_object():
    assert parse_json_line('{"answer": "mars"}') == {"answer": "mars"}


def test_parse_json_line_ignores_scalar_lines():
    with pytest.raises(AssertionError, match="No JSON body in output"):
        parse_json_line('"just a string"\n42\n')
