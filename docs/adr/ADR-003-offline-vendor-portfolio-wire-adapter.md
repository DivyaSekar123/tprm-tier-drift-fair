# ADR-003: Decouple Vendor Telemetry via an Offline JSON Wire Adapter

- **Status:** Accepted
- **Date:** 2026-12-17

## Context

Enterprise vendor inventories live across OneTrust, Archer, ServiceNow VRM, and CMDB exports.
Tightly coupling the FAIR engine to a single vendor-risk SaaS API prevents reproducible testing.

## Decision

Isolate all ingestion in `src/tprm_fair/adapter.py` with strict schema validation (required keys,
allowed `data_class` and `exposure_surface` enums, valid tier bounds `1..3`, non-negative
`attestation_age_days`). Reject malformed inputs with `ValueError` mapped to CLI exit code `2`.

## Consequences

- Clean separation between exit code `1` (policy drift breach) and exit code `2` (invalid input
  contract).
