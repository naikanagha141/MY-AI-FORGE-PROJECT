# Changelog

All notable changes to AI-FORGE are documented in this file.

## [Unreleased]

### Phase 1 — Product, Requirements, Architecture & Wireframes
- Initialized `ai-forge` repository structure, `.gitignore`, `.env.example`, and documentation layout.
- Authored Phase 1 documentation: PRD, Functional & Non-Functional Specifications, RBAC Permission Matrix, Adaptive SDLC Workflow Design, Complete UI/UX Wireframes (26+ screens), System & Frontend Architecture, Database Design & ER Diagrams, API Contracts, Agent & Model Router Architecture, RAG & ML Design, Security Architecture, GitHub Integration, and Testing Strategy.

### Phase 2 Foundation — Backend Modular Structure & Connectivity
- Created `backend/` modular monolith layout (`api`, `core`, `models`, `schemas`, `repositories`, `services`, `workflows`, `agents`, `orchestration`, `rag`, `ml`, `integrations`).
- Implemented async configuration (`pydantic-settings`), structured JSON logging, SQLAlchemy 2.0 async engine (`psycopg`), Redis client + distributed lock helper, Transactional Outbox model/service, Taskiq broker setup, Alembic migration skeleton, and `/api/v1/health/live` + `/api/v1/health/ready` connectivity endpoints.
- Added `infrastructure/docker/docker-compose.yml` (PostgreSQL 16 + pgvector, Redis 7, MinIO) and `.github/workflows/ci.yml`.
