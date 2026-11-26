# One-Way Door Checklist: Fullstack Web / SaaS

Scan for gaps NOT already answered by user prompt or `.forge/constitution.md`:

1. **User Roles & Workspace Tenancy**
   - Personal accounts vs. organizations/teams with member roles and invitations?
   - Public vs. authenticated routes; SSR/SEO needs vs. pure SPA dashboard?
2. **State & Data Ownership**
   - Source of truth (PostgreSQL via server actions / REST / tRPC) vs. optimistic client state vs. real-time sync (SSE/WebSocket)?
3. **Billing, Quotas & External Integrations**
   - Payment provider, subscription tiers, usage metering, webhook reconciliation?
   - Email/notification provider, file uploads (direct-to-object-storage signed URLs vs. server proxy)?
4. **Security & Browser Boundaries**
   - Session storage (HTTP-only cookies vs. tokens), CSRF protection, CORS policy, RBAC enforcement strictly server-side.
5. **Deployment & Asset Hosting**
   - Self-hosted Docker vs. Vercel/Cloudflare/Fly; environment separation (dev/staging/prod).
6. **Non-Goals for v1**
   - Mobile native app, offline-first sync, i18n, white-label theming, custom enterprise SSO — explicitly defer unless required now.
