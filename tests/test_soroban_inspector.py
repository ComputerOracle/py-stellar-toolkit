from types import SimpleNamespace

from stellar_sdk.soroban_inspector import format_diagnostic_event, summarize_footprint


class TestSorobanInspector:
    def test_summarize_footprint_from_mapping(self):
        footprint = {
            "read_only": [
                {"type": "contract_code"},
                {"type": "contract_data"},
            ],
            "read_write": [
                {"type": "contract_data"},
                {"type": "account"},
            ],
        }
        summary = summarize_footprint(footprint)
        assert summary == {
            "read_only_count": 2,
            "read_write_count": 2,
            "total_keys": 4,
            "read_only_types": {"contract_code": 1, "contract_data": 1},
            "read_write_types": {"contract_data": 1, "account": 1},
        }

    def test_summarize_footprint_from_object(self):
        footprint = SimpleNamespace(
            read_only=[SimpleNamespace(type=SimpleNamespace(name="CONTRACT_DATA"))],
            read_write=[],
        )
        summary = summarize_footprint(footprint)
        assert summary["read_only_count"] == 1
        assert summary["read_write_count"] == 0
        assert summary["read_only_types"] == {"contract_data": 1}

    def test_format_diagnostic_event(self):
        raw = {
            "contractId": "CAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABSC4",
            "type": "CONTRACT",
            "topic": ["transfer", "GABC"],
            "value": {"amount": 1000},
            "inSuccessfulContractCall": True,
        }
        formatted = format_diagnostic_event(raw)
        assert formatted == {
            "contract_id": "CAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABSC4",
            "type": "contract",
            "topics": ["transfer", "GABC"],
            "data": {"amount": 1000},
            "in_successful_contract_call": True,
        }
