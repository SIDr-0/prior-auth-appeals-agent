from app.persistence.dev_seed_loader import load_dev_synthetic_header_seed


def main() -> None:
    """Load the local dev SQLite database with the synthetic control backbone seed."""

    load_summary = load_dev_synthetic_header_seed()
    print(
        "Loaded synthetic dev seed: "
        f"{load_summary.case_header_count} case headers, "
        f"{load_summary.artifact_header_count} artifact headers, "
        f"{load_summary.artifact_version_count} artifact versions, "
        f"{load_summary.intake_payload_count} intake payloads, "
        f"{load_summary.audit_event_count} audit events."
    )


if __name__ == "__main__":
    main()
