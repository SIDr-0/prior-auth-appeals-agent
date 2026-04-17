from app.persistence.dev_seed_loader import load_dev_synthetic_header_seed


def main() -> None:
    """Load the local dev SQLite database with the synthetic control and truth-layer seed."""

    load_summary = load_dev_synthetic_header_seed()
    print(
        "Loaded synthetic dev seed: "
        f"{load_summary.case_header_count} case headers, "
        f"{load_summary.artifact_header_count} artifact headers, "
        f"{load_summary.artifact_version_count} artifact versions, "
        f"{load_summary.intake_payload_count} intake payloads, "
        f"{load_summary.source_document_count} source documents, "
        f"{load_summary.policy_snapshot_count} policy snapshots, "
        f"{load_summary.policy_criterion_count} policy criteria, "
        f"{load_summary.evidence_ledger_entry_count} evidence ledger entries, "
        f"{load_summary.case_criterion_assessment_count} criterion assessments, "
        f"{load_summary.criterion_assessment_evidence_link_count} assessment-evidence links, "
        f"{load_summary.audit_event_count} audit events."
    )


if __name__ == "__main__":
    main()
