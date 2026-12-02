# AI-FORGE — Future Prospects (Deferred Scope)

The following infrastructure and scaling capabilities have been intentionally moved to **Future Prospects** so the core AI-FORGE platform runs lean, natively on Windows 11, and free of container/cloud overhead during current development:

1. **Docker & Containerization:** Containerizing Next.js, FastAPI, background workers, and PostgreSQL (`pgvector`) via Docker / Docker Compose.
2. **Cloud Deployment (AWS / Azure):** Managed cloud hosting, Kubernetes/ECS orchestration, cloud load balancers, managed RDS, and Prometheus/Grafana cloud observability.
3. **Managed Object Storage (S3 / Azure Blob):** Migrating from `LocalFileStorage` (`./storage/`) to cloud object storage via the same storage interface.
4. **Horizontal Multi-Node Scaling (Redis Pub/Sub & External Broker):** Adding Redis only if AI-FORGE scales beyond a single modular-monolith host to multiple distributed worker nodes.
