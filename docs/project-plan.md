# CogniStream — Initial Project Plan

## Objective

Build a data pipeline and interactive dashboard for analyzing developer flow-state, cognitive load indicators, interruptions, and context switching.

## Planned Development Phases

### Phase 1 — Foundation and Extraction
- Create the repository structure.
- Configure the Python environment.
- Build mock GitHub, Slack, and IDE event extractors.
- Define a unified event schema.
- Add data validation.
- Configure Airflow and create an extraction DAG.

### Phase 2 — Data Modeling and Initial UI
- Set up ClickHouse.
- Design timestamped event tables.
- Clean and transform events with Polars.
- Load transformed events into ClickHouse.
- Initialize React and Tremor.js.
- Display initial activity metrics.

### Phase 3 — Flow-State Analytics
- Define rules for uninterrupted focus blocks.
- Identify interruption events and their sources.
- Calculate context-switching metrics.
- Visualize focus sessions and interruptions.

### Phase 4 — API and Integration
- Build FastAPI endpoints.
- Retrieve aggregates from ClickHouse.
- Connect the React dashboard to the API.
- Test and refine the complete application.

### Phase 5 — Final Review
- Run end-to-end tests.
- Complete project documentation and report.
- Prepare presentation slides.
- Capture evidence and prepare the final demonstration.

## Development Principles

- Use synthetic or authorized data only.
- Keep credentials outside the repository.
- Make small, meaningful, testable changes.
- Document assumptions behind analytical metrics.
- Commit completed work to the tracked GitHub branch.
