## Case 01 — Public brochure and information site

**Minimum architecture hypothesis:** R1 static publishing and browser-side local behavior.

**Critical user journey:** Read mission, navigate, use local interaction, contact team through an honestly labeled external channel.

**Main failure and abuse routes:** Domain registrar, publishing tokens, external script embeds and false submission confirmation.

**Minimum evidence-bearing controls:** Protected administrator account; immutable release and rollback; accessibility check; content/contact verification.

**Negative / recovery probe:** Poison the contact address or expire the domain/TLS certificate in an authorized simulation; a user must see an accurate state..

**Maintenance and handover boundary:** Customer owns domain and content; supplier provides source, publish guide, asset rights and one rollback rehearsal.

**Exit condition:** A new authorized operator can explain this architecture, execute a representative change and identify what remains untested.
