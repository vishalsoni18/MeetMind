"""
Tests for the JSON parser / LLM output validator.
"""

import json
import pytest
from utils.json_parser import parse_and_validate_analysis
from utils.validation import JSONParseError


VALID_JSON = {
    "executive_summary": "The team discussed deployment plans and assigned tasks.",
    "key_topics": ["Deployment", "CI/CD pipeline", "Documentation"],
    "key_decisions": ["Deploy application by Friday", "Use GitHub Actions for CI/CD"],
    "action_items": [
        {
            "task": "Prepare deployment documentation",
            "owner": "Vishal",
            "deadline": "Friday",
            "priority": "High",
        },
        {
            "task": "Review CI/CD pipeline configuration",
            "owner": "Priya",
            "deadline": "Not specified",
            "priority": "Medium",
        },
    ],
    "open_questions": ["What is the rollback strategy if the deployment fails?"],
    "risks_or_blockers": ["Staging environment is not yet provisioned"],
}


class TestParseAndValidateAnalysis:

    def test_valid_complete_json(self):
        raw = json.dumps(VALID_JSON)
        analysis = parse_and_validate_analysis(raw)
        assert analysis.executive_summary == VALID_JSON["executive_summary"]
        assert len(analysis.key_topics) == 3
        assert len(analysis.action_items) == 2
        assert analysis.action_items[0].owner == "Vishal"
        assert analysis.action_items[0].priority == "High"

    def test_missing_optional_fields_filled_with_defaults(self):
        """Fields missing from the JSON should get sensible defaults."""
        minimal = {"executive_summary": "A short meeting."}
        analysis = parse_and_validate_analysis(json.dumps(minimal))
        assert analysis.key_topics == []
        assert analysis.action_items == []
        assert analysis.open_questions == []

    def test_empty_string_raises(self):
        with pytest.raises(JSONParseError, match="empty"):
            parse_and_validate_analysis("")

    def test_malformed_json_raises(self):
        with pytest.raises(JSONParseError):
            parse_and_validate_analysis("{not valid json}")

    def test_action_items_as_strings_normalised(self):
        """LLM sometimes returns action items as plain strings."""
        data = {
            "executive_summary": "Meeting summary.",
            "action_items": ["Write tests", "Deploy to staging"],
        }
        analysis = parse_and_validate_analysis(json.dumps(data))
        assert len(analysis.action_items) == 2
        assert analysis.action_items[0].task == "Write tests"
        assert analysis.action_items[0].owner == "Unassigned"

    def test_list_fields_as_strings_normalised(self):
        """LLM sometimes returns newline-separated strings instead of arrays."""
        data = {
            "executive_summary": "Summary.",
            "key_topics": "Topic A\nTopic B\nTopic C",
            "key_decisions": "Decision 1\nDecision 2",
        }
        analysis = parse_and_validate_analysis(json.dumps(data))
        assert len(analysis.key_topics) == 3
        assert len(analysis.key_decisions) == 2

    def test_action_item_alternative_field_names(self):
        """Handle 'description' instead of 'task', 'assignee' instead of 'owner'."""
        data = {
            "executive_summary": "Summary.",
            "action_items": [
                {"description": "Write unit tests", "assignee": "Alice", "due_date": "Monday"}
            ],
        }
        analysis = parse_and_validate_analysis(json.dumps(data))
        assert analysis.action_items[0].task == "Write unit tests"
        assert analysis.action_items[0].owner == "Alice"
        assert analysis.action_items[0].deadline == "Monday"

    def test_empty_arrays_accepted(self):
        data = {
            "executive_summary": "Empty meeting.",
            "key_topics": [],
            "key_decisions": [],
            "action_items": [],
            "open_questions": [],
            "risks_or_blockers": [],
        }
        analysis = parse_and_validate_analysis(json.dumps(data))
        assert analysis.action_items == []
