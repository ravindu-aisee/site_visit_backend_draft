-- =============================================================================
-- Agno 2.5.x Infrastructure Tables
-- Schema: ai  (AsyncPostgresDb default)
--
-- Run this once in Supabase SQL Editor BEFORE starting the agents service.
-- All tables use IF NOT EXISTS so it is safe to re-run.
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS ai;

-- -----------------------------------------------------------------------------
-- agno_schema_versions  — tracks which migration version each table is on
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_schema_versions (
    table_name  TEXT        NOT NULL,
    version     TEXT        NOT NULL,
    created_at  TEXT        NOT NULL,
    updated_at  TEXT,
    PRIMARY KEY (table_name)
);

-- -----------------------------------------------------------------------------
-- agno_sessions  — one row per visitor session (agent conversation history)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_sessions (
    session_id    TEXT        NOT NULL,
    session_type  TEXT        NOT NULL,
    agent_id      TEXT,
    team_id       TEXT,
    workflow_id   TEXT,
    user_id       TEXT,
    session_data  JSONB,
    agent_data    JSONB,
    team_data     JSONB,
    workflow_data JSONB,
    metadata      JSONB,
    runs          JSONB,
    summary       JSONB,
    created_at    BIGINT      NOT NULL,
    updated_at    BIGINT,
    PRIMARY KEY (session_id)
);
CREATE INDEX IF NOT EXISTS agno_sessions_session_type_idx  ON ai.agno_sessions (session_type);
CREATE INDEX IF NOT EXISTS agno_sessions_created_at_idx    ON ai.agno_sessions (created_at);

-- -----------------------------------------------------------------------------
-- agno_memories  — per-user long-term memory stored by the agent
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_memories (
    memory_id  TEXT    NOT NULL,
    memory     JSONB   NOT NULL,
    feedback   TEXT,
    input      TEXT,
    agent_id   TEXT,
    team_id    TEXT,
    user_id    TEXT,
    topics     JSONB,
    created_at BIGINT  NOT NULL,
    updated_at BIGINT,
    PRIMARY KEY (memory_id)
);
CREATE INDEX IF NOT EXISTS agno_memories_user_id_idx    ON ai.agno_memories (user_id);
CREATE INDEX IF NOT EXISTS agno_memories_created_at_idx ON ai.agno_memories (created_at);
CREATE INDEX IF NOT EXISTS agno_memories_updated_at_idx ON ai.agno_memories (updated_at);

-- -----------------------------------------------------------------------------
-- agno_metrics  — daily aggregated usage metrics
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_metrics (
    id                       TEXT    NOT NULL,
    agent_runs_count         BIGINT  NOT NULL DEFAULT 0,
    team_runs_count          BIGINT  NOT NULL DEFAULT 0,
    workflow_runs_count      BIGINT  NOT NULL DEFAULT 0,
    agent_sessions_count     BIGINT  NOT NULL DEFAULT 0,
    team_sessions_count      BIGINT  NOT NULL DEFAULT 0,
    workflow_sessions_count  BIGINT  NOT NULL DEFAULT 0,
    users_count              BIGINT  NOT NULL DEFAULT 0,
    token_metrics            JSONB   NOT NULL DEFAULT '{}',
    model_metrics            JSONB   NOT NULL DEFAULT '{}',
    date                     DATE    NOT NULL,
    aggregation_period       TEXT    NOT NULL,
    created_at               BIGINT  NOT NULL,
    updated_at               BIGINT,
    completed                BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (id),
    CONSTRAINT uq_metrics_date_period UNIQUE (date, aggregation_period)
);
CREATE INDEX IF NOT EXISTS agno_metrics_date_idx ON ai.agno_metrics (date);

-- -----------------------------------------------------------------------------
-- agno_eval_runs  — evaluation run records
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_eval_runs (
    run_id                    TEXT    NOT NULL,
    eval_type                 TEXT    NOT NULL,
    eval_data                 JSONB   NOT NULL,
    eval_input                JSONB   NOT NULL,
    name                      TEXT,
    agent_id                  TEXT,
    team_id                   TEXT,
    workflow_id               TEXT,
    model_id                  TEXT,
    model_provider            TEXT,
    evaluated_component_name  TEXT,
    created_at                BIGINT  NOT NULL,
    updated_at                BIGINT,
    PRIMARY KEY (run_id)
);
CREATE INDEX IF NOT EXISTS agno_eval_runs_created_at_idx ON ai.agno_eval_runs (created_at);

-- -----------------------------------------------------------------------------
-- agno_knowledge  — knowledge base entries
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_knowledge (
    id             TEXT    NOT NULL,
    name           TEXT    NOT NULL,
    description    TEXT    NOT NULL,
    metadata       JSONB,
    type           TEXT,
    size           BIGINT,
    linked_to      TEXT,
    access_count   BIGINT,
    status         TEXT,
    status_message TEXT,
    created_at     BIGINT,
    updated_at     BIGINT,
    external_id    TEXT,
    PRIMARY KEY (id)
);

-- -----------------------------------------------------------------------------
-- agno_culture  — cultural knowledge / learnings
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_culture (
    id         TEXT    NOT NULL,
    name       TEXT    NOT NULL,
    summary    TEXT,
    content    JSONB,
    metadata   JSONB,
    input      TEXT,
    created_at BIGINT,
    updated_at BIGINT,
    agent_id   TEXT,
    team_id    TEXT,
    PRIMARY KEY (id)
);
CREATE INDEX IF NOT EXISTS agno_culture_name_idx ON ai.agno_culture (name);

-- -----------------------------------------------------------------------------
-- agno_learnings  — agent learnings persisted across sessions
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_learnings (
    learning_id   TEXT   NOT NULL,
    learning_type TEXT   NOT NULL,
    namespace     TEXT,
    user_id       TEXT,
    agent_id      TEXT,
    team_id       TEXT,
    workflow_id   TEXT,
    session_id    TEXT,
    entity_id     TEXT,
    entity_type   TEXT,
    content       JSONB  NOT NULL,
    metadata      JSONB,
    created_at    BIGINT NOT NULL,
    updated_at    BIGINT,
    PRIMARY KEY (learning_id)
);
CREATE INDEX IF NOT EXISTS agno_learnings_learning_type_idx ON ai.agno_learnings (learning_type);
CREATE INDEX IF NOT EXISTS agno_learnings_namespace_idx     ON ai.agno_learnings (namespace);
CREATE INDEX IF NOT EXISTS agno_learnings_user_id_idx       ON ai.agno_learnings (user_id);
CREATE INDEX IF NOT EXISTS agno_learnings_agent_id_idx      ON ai.agno_learnings (agent_id);
CREATE INDEX IF NOT EXISTS agno_learnings_session_id_idx    ON ai.agno_learnings (session_id);
CREATE INDEX IF NOT EXISTS agno_learnings_created_at_idx    ON ai.agno_learnings (created_at);

-- -----------------------------------------------------------------------------
-- agno_traces  — distributed traces (parent of spans)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_traces (
    trace_id   TEXT NOT NULL,
    name       TEXT NOT NULL,
    status     TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time   TEXT NOT NULL,
    duration_ms BIGINT NOT NULL,
    run_id     TEXT,
    session_id TEXT,
    user_id    TEXT,
    agent_id   TEXT,
    team_id    TEXT,
    workflow_id TEXT,
    created_at  TEXT NOT NULL,
    PRIMARY KEY (trace_id)
);
CREATE INDEX IF NOT EXISTS agno_traces_status_idx     ON ai.agno_traces (status);
CREATE INDEX IF NOT EXISTS agno_traces_start_time_idx ON ai.agno_traces (start_time);
CREATE INDEX IF NOT EXISTS agno_traces_run_id_idx     ON ai.agno_traces (run_id);
CREATE INDEX IF NOT EXISTS agno_traces_session_id_idx ON ai.agno_traces (session_id);
CREATE INDEX IF NOT EXISTS agno_traces_user_id_idx    ON ai.agno_traces (user_id);
CREATE INDEX IF NOT EXISTS agno_traces_agent_id_idx   ON ai.agno_traces (agent_id);
CREATE INDEX IF NOT EXISTS agno_traces_created_at_idx ON ai.agno_traces (created_at);

-- -----------------------------------------------------------------------------
-- agno_spans  — individual span records within a trace
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_spans (
    span_id        TEXT   NOT NULL,
    trace_id       TEXT   NOT NULL REFERENCES ai.agno_traces (trace_id),
    parent_span_id TEXT,
    name           TEXT   NOT NULL,
    span_kind      TEXT   NOT NULL,
    status_code    TEXT   NOT NULL,
    status_message TEXT,
    start_time     TEXT   NOT NULL,
    end_time       TEXT   NOT NULL,
    duration_ms    BIGINT NOT NULL,
    attributes     JSONB,
    created_at     TEXT   NOT NULL,
    PRIMARY KEY (span_id)
);
CREATE INDEX IF NOT EXISTS agno_spans_trace_id_idx      ON ai.agno_spans (trace_id);
CREATE INDEX IF NOT EXISTS agno_spans_parent_span_id_idx ON ai.agno_spans (parent_span_id);
CREATE INDEX IF NOT EXISTS agno_spans_start_time_idx    ON ai.agno_spans (start_time);
CREATE INDEX IF NOT EXISTS agno_spans_created_at_idx    ON ai.agno_spans (created_at);

-- -----------------------------------------------------------------------------
-- agno_schedules  — cron-style scheduled jobs
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_schedules (
    id                   TEXT    NOT NULL,
    name                 TEXT    NOT NULL,
    description          TEXT,
    method               TEXT    NOT NULL,
    endpoint             TEXT    NOT NULL,
    payload              JSONB,
    cron_expr            TEXT    NOT NULL,
    timezone             TEXT    NOT NULL,
    timeout_seconds      BIGINT  NOT NULL,
    max_retries          BIGINT  NOT NULL,
    retry_delay_seconds  BIGINT  NOT NULL,
    enabled              BOOLEAN NOT NULL DEFAULT TRUE,
    next_run_at          BIGINT,
    locked_by            TEXT,
    locked_at            BIGINT,
    created_at           BIGINT  NOT NULL,
    updated_at           BIGINT,
    PRIMARY KEY (id)
);
CREATE INDEX IF NOT EXISTS agno_schedules_name_idx        ON ai.agno_schedules (name);
CREATE INDEX IF NOT EXISTS agno_schedules_next_run_at_idx ON ai.agno_schedules (next_run_at);
CREATE INDEX IF NOT EXISTS agno_schedules_created_at_idx  ON ai.agno_schedules (created_at);
CREATE INDEX IF NOT EXISTS agno_schedules_enabled_next_run_at_idx ON ai.agno_schedules (enabled, next_run_at);

-- -----------------------------------------------------------------------------
-- agno_schedule_runs  — execution history for scheduled jobs
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_schedule_runs (
    id           TEXT   NOT NULL,
    schedule_id  TEXT   NOT NULL REFERENCES ai.agno_schedules (id) ON DELETE CASCADE,
    attempt      BIGINT NOT NULL,
    triggered_at BIGINT,
    completed_at BIGINT,
    status       TEXT   NOT NULL,
    status_code  BIGINT,
    run_id       TEXT,
    session_id   TEXT,
    error        TEXT,
    input        JSONB,
    output       JSONB,
    requirements JSONB,
    created_at   BIGINT NOT NULL,
    PRIMARY KEY (id)
);
CREATE INDEX IF NOT EXISTS agno_schedule_runs_schedule_id_idx ON ai.agno_schedule_runs (schedule_id);
CREATE INDEX IF NOT EXISTS agno_schedule_runs_status_idx      ON ai.agno_schedule_runs (status);
CREATE INDEX IF NOT EXISTS agno_schedule_runs_created_at_idx  ON ai.agno_schedule_runs (created_at);

-- -----------------------------------------------------------------------------
-- agno_approvals  — human-in-the-loop approval requests
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai.agno_approvals (
    id               TEXT   NOT NULL,
    run_id           TEXT   NOT NULL,
    session_id       TEXT   NOT NULL,
    status           TEXT   NOT NULL,
    source_type      TEXT   NOT NULL,
    approval_type    TEXT,
    pause_type       TEXT   NOT NULL,
    tool_name        TEXT,
    tool_args        JSONB,
    expires_at       BIGINT,
    agent_id         TEXT,
    team_id          TEXT,
    workflow_id      TEXT,
    user_id          TEXT,
    schedule_id      TEXT,
    schedule_run_id  TEXT,
    source_name      TEXT,
    requirements     JSONB,
    context          JSONB,
    resolution_data  JSONB,
    resolved_by      TEXT,
    resolved_at      BIGINT,
    created_at       BIGINT NOT NULL,
    updated_at       BIGINT,
    run_status       TEXT,
    PRIMARY KEY (id)
);
CREATE INDEX IF NOT EXISTS agno_approvals_run_id_idx          ON ai.agno_approvals (run_id);
CREATE INDEX IF NOT EXISTS agno_approvals_session_id_idx      ON ai.agno_approvals (session_id);
CREATE INDEX IF NOT EXISTS agno_approvals_status_idx          ON ai.agno_approvals (status);
CREATE INDEX IF NOT EXISTS agno_approvals_source_type_idx     ON ai.agno_approvals (source_type);
CREATE INDEX IF NOT EXISTS agno_approvals_approval_type_idx   ON ai.agno_approvals (approval_type);
CREATE INDEX IF NOT EXISTS agno_approvals_pause_type_idx      ON ai.agno_approvals (pause_type);
CREATE INDEX IF NOT EXISTS agno_approvals_agent_id_idx        ON ai.agno_approvals (agent_id);
CREATE INDEX IF NOT EXISTS agno_approvals_user_id_idx         ON ai.agno_approvals (user_id);
CREATE INDEX IF NOT EXISTS agno_approvals_run_status_idx      ON ai.agno_approvals (run_status);
CREATE INDEX IF NOT EXISTS agno_approvals_created_at_idx      ON ai.agno_approvals (created_at);

-- -----------------------------------------------------------------------------
-- Verify
-- -----------------------------------------------------------------------------
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'ai'
ORDER BY table_name;
