import database


def setup_test_db(monkeypatch, tmp_path):
    test_db = tmp_path / "test_leadflow.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)
    database.init_db()


def make_lead(
    lead_id="lead-1",
    source="website",
    email="test@example.com",
    phone="9876543210",
    sender_id=None,
    event_id="event-1",
    message="We need an AI chatbot."
):
    return {
        "id": lead_id,
        "source": source,
        "name": "Test User",
        "email": email,
        "phone": phone,
        "company": "ABC Technologies",
        "sender_id": sender_id,
        "message": message,
        "received_at": "2026-12-18T10:00:00+00:00",
        "event_id": event_id,
    }


def test_save_new_lead(monkeypatch, tmp_path):
    setup_test_db(monkeypatch, tmp_path)

    result = database.save_lead(make_lead())

    assert result["id"] == "lead-1"
    assert result["duplicate"] is False
    assert result["duplicate_event"] is False


def test_duplicate_event_is_not_processed_twice(monkeypatch, tmp_path):
    setup_test_db(monkeypatch, tmp_path)

    first = database.save_lead(make_lead())
    second = database.save_lead(
        make_lead(lead_id="lead-2")
    )

    assert first["id"] == second["id"]
    assert second["duplicate_event"] is True


def test_same_email_is_deduplicated_across_sources(
    monkeypatch, tmp_path
):
    setup_test_db(monkeypatch, tmp_path)

    first = database.save_lead(make_lead())

    second = database.save_lead(
        make_lead(
            lead_id="lead-2",
            source="instagram",
            phone=None,
            sender_id="instagram-user-123",
            event_id="event-2",
        )
    )

    assert first["id"] == second["id"]
    assert second["duplicate"] is True
    assert second["duplicate_event"] is False


def test_phone_number_is_normalized(monkeypatch, tmp_path):
    setup_test_db(monkeypatch, tmp_path)

    result = database.save_lead(
        make_lead(phone="+91 98765-43210")
    )

    assert result["phone"] == "9876543210"


def test_audit_log_is_saved(monkeypatch, tmp_path):
    setup_test_db(monkeypatch, tmp_path)

    lead = database.save_lead(make_lead())

    database.log_audit(
        lead["id"],
        "TEST_EVENT",
        {"status": "success"}
    )

    with database.get_connection() as conn:
        row = conn.execute(
            "SELECT event_type FROM audit_logs WHERE lead_id = ?",
            (lead["id"],)
        ).fetchone()

    assert row["event_type"] == "TEST_EVENT"
def test_same_phone_is_deduplicated_across_sources(
    monkeypatch, tmp_path
):
    setup_test_db(monkeypatch, tmp_path)

    first = database.save_lead(make_lead())

    second = database.save_lead(
        make_lead(
            lead_id="lead-2",
            source="instagram",
            email=None,
            phone="+91 98765-43210",
            sender_id="instagram-user-456",
            event_id="event-2",
        )
    )

    assert first["id"] == second["id"]
    assert second["duplicate"] is True


def test_new_event_from_same_customer_reuses_lead(
    monkeypatch, tmp_path
):
    setup_test_db(monkeypatch, tmp_path)

    first = database.save_lead(make_lead())

    second = database.save_lead(
        make_lead(
            lead_id="lead-2",
            event_id="event-2",
            message="We also need an AI assistant.",
        )
    )

    assert first["id"] == second["id"]
    assert second["duplicate"] is True
    assert second["duplicate_event"] is False
