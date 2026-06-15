"""Tests for Credential data model."""

from __future__ import annotations

from datetime import datetime, timezone

from securevault.vault.credential import Credential


class TestCredential:
    """Tests for the Credential dataclass."""

    def test_default_values(self) -> None:
        c = Credential()
        assert c.id is None
        assert c.title == ""
        assert c.username == ""
        assert c.password_encrypted == b""
        assert c.url == ""
        assert c.notes_encrypted == b""
        assert c.category_id is None
        assert c.tags == []
        assert c.is_favourite is False
        assert c.is_archived is False

    def test_created_at_is_utc(self) -> None:
        c = Credential()
        assert c.created_at.tzinfo == timezone.utc

    def test_updated_at_is_utc(self) -> None:
        c = Credential()
        assert c.updated_at.tzinfo == timezone.utc

    def test_to_dict(self) -> None:
        c = Credential(
            id="cred-1",
            title="GitHub",
            username="user@example.com",
            url="https://github.com",
            tags=["dev", "work"],
            is_favourite=True,
        )
        d = c.to_dict()
        assert d["id"] == "cred-1"
        assert d["title"] == "GitHub"
        assert d["username"] == "user@example.com"
        assert d["url"] == "https://github.com"
        assert d["tags"] == ["dev", "work"]
        assert d["is_favourite"] is True
        assert d["is_archived"] is False

    def test_to_dict_datetime_iso(self) -> None:
        c = Credential()
        d = c.to_dict()
        # Should be parseable ISO format
        datetime.fromisoformat(d["created_at"])
        datetime.fromisoformat(d["updated_at"])

    def test_to_dict_does_not_include_encrypted_fields(self) -> None:
        c = Credential(
            password_encrypted=b"encrypted",
            notes_encrypted=b"encrypted notes",
        )
        d = c.to_dict()
        assert "password_encrypted" not in d
        assert "notes_encrypted" not in d

    def test_mutable_tags(self) -> None:
        c = Credential()
        c.tags.append("security")
        assert c.tags == ["security"]

    def test_custom_values(self) -> None:
        c = Credential(
            id="c-2",
            title="AWS",
            username="admin",
            url="https://aws.amazon.com",
            category_id="cat-cloud",
            tags=["cloud", "aws"],
            is_favourite=True,
            is_archived=False,
        )
        assert c.id == "c-2"
        assert c.category_id == "cat-cloud"
