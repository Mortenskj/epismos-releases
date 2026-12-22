## Case 02 — Editorial magazine with content management

**Minimum architecture hypothesis:** R1 static generation with controlled CMS, or R2 if live editing is required.

**Critical user journey:** Editor drafts; reviewer approves; readers consume; archives remain link-stable.

**Main failure and abuse routes:** Editor/admin role boundaries, stored XSS, media uploads and SEO migrations.

**Minimum evidence-bearing controls:** Content permissions; staged preview; sanitization; asset scanning; build versioning; export.

**Negative / recovery probe:** Inject safe markup into a draft, attempt publication with viewer credentials and restore an earlier revision..

**Maintenance and handover boundary:** Newsroom owns content policy and images; maintainers own CMS upgrades, backups and roles.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.
