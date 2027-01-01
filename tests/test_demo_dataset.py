from src.processing.generate_demo_dataset import generate_dataset
from src.processing.activity_merger import standardize_event


def test_demo_dataset_has_five_developers_and_two_sources():
    github, slack = generate_dataset(days=7, seed=7)
    assert github and slack
    assert {event["source"] for event in github} == {"github"}
    assert {event["source"] for event in slack} == {"slack"}
    developers = {event["developer_id"] for event in github + slack}
    assert developers == {"DEV001", "DEV002", "DEV003", "DEV004", "DEV005"}


def test_demo_dataset_is_reproducible_and_has_unique_ids():
    first = generate_dataset(days=5, seed=11)
    second = generate_dataset(days=5, seed=11)
    assert first == second
    events = first[0] + first[1]
    ids = [event["event_id"] for event in events]
    assert len(ids) == len(set(ids))


def test_standardized_event_has_database_metadata():
    event = {
        "event_id": "GH-TEST", "source": "github", "event_type": "commit",
        "developer_id": "DEV001", "timestamp": "2027-01-01T10:00:00+00:00",
        "description": "Test commit", "repository": "CogniStream",
    }
    normalized = standardize_event(event)
    assert normalized["context"] == "CogniStream"
    assert normalized["metadata"]["repository"] == "CogniStream"
