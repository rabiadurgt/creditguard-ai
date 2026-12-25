from src.rag.policy_loader import load_policies


def test_load_policies_returns_text_and_source(tmp_path):
    policy_dir = tmp_path / "policies"
    policy_dir.mkdir()

    (policy_dir / "policy_income.md").write_text(
        "Income policy content",
        encoding="utf-8",
    )
    (policy_dir / "policy_credit.md").write_text(
        "Credit policy content",
        encoding="utf-8",
    )

    documents = load_policies(str(policy_dir))

    assert len(documents) == 2
    assert documents[0] == {
        "text": "Credit policy content",
        "source": "policy_credit",
    }
    assert documents[1] == {
        "text": "Income policy content",
        "source": "policy_income",
    }


def test_load_policies_returns_empty_list_for_empty_directory(tmp_path):
    policy_dir = tmp_path / "policies"
    policy_dir.mkdir()

    documents = load_policies(str(policy_dir))

    assert documents == []


def test_load_policies_ignores_non_markdown_files(tmp_path):
    policy_dir = tmp_path / "policies"
    policy_dir.mkdir()

    (policy_dir / "policy_credit.md").write_text(
        "Credit policy content",
        encoding="utf-8",
    )
    (policy_dir / "notes.txt").write_text(
        "This file should be ignored",
        encoding="utf-8",
    )

    documents = load_policies(str(policy_dir))

    assert len(documents) == 1
    assert documents[0]["source"] == "policy_credit"
    assert documents[0]["text"] == "Credit policy content"
