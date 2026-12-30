# Bamboo CMake package qualification

## Why

The reviewed Bamboo package plan currently lives in Drip, while the package itself is developed in this repository. Bring its Bamboo-owned requirements and delivery evidence here so implementation can proceed from a local, complete contract.

## What Changes

- Transfer the B01–B25 package requirements, standalone CTest design, and dependency-ordered implementation queue into Bamboo.
- Preserve the source plan's approval states, unresolved decisions, platform evidence requirements, and release gates.
- Keep Panda and Drip consumer migrations in their respective repositories.

## Capabilities

### New Capabilities

- `bamboo-adoption`: explicit feature application and qualification of the reusable Bamboo CMake package for consumer adoption.

### Modified Capabilities

None.

## Impact

The standalone CMake package, its public `bamboo_*` API, module layout, CTest suite, CI, user documentation, and evidence required before a consumer adopts a reviewed immutable package revision.
