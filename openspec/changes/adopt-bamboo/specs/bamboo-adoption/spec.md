# Spec Delta

## Purpose

Defines how consumers explicitly configure the reusable Bamboo CMake package and the evidence required to qualify a package revision for adoption.

## ADDED Requirements

### Requirement: Explicit feature application

Bamboo SHALL remain inert until a consumer explicitly selects features, and SHALL validate each effective project or target selection before applying any feature in that selection.

#### Scenario: Isolated and validated feature selections

- **WHEN** sibling projects select different features and one requests an invalid combination
- **THEN** each project's selections remain isolated and the invalid configuration fails before any selected feature is applied

### Requirement: Package qualification

Bamboo SHALL provide a standalone CTest suite that verifies its public contracts and records evidence for a candidate revision across the approved platform matrix.

#### Scenario: Candidate revision review

- **WHEN** a Bamboo revision is reviewed for consumer adoption
- **THEN** the review records the exact revision, clean consumer results, tool versions, platform results, and hardware evidence separately, while skipped checks remain pending
