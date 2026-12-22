# Minimal release gate template

- [ ] Decision record identifies the user journey, trust boundary and owner.
- [ ] Release artifact and dependency versions are frozen and recorded.
- [ ] Critical journeys and negative security tests pass in relevant staging.
- [ ] Accessibility, narrow viewport and reduced motion verified at named devices/browser versions.
- [ ] Secrets absent from frontend bundles and unauthorized logs.
- [ ] New privileges and third-party data flows approved.
- [ ] Database changes tested for old/new version compatibility.
- [ ] Recovery and rollback runbooks reviewed; explicit last good release retained.
- [ ] Domain/DNS/TLS, content, data, and external vendor owners are identified.
- [ ] Customer acceptance and maintenance/incident responsibility are written.
- [ ] Open risks and NOT_RUN tests are disclosed rather than marked green.
