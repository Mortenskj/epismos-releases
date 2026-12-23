# Data and side-effect boundary

The intended source package contains the picMOS skill, knowledge/recipe references and
optional local helpers. It excludes private photographs, CVs, phone numbers, account
email, credentials, source PDFs and old MCP/cloud services. The full author name is
intentional. Creator-stored metadata is a separate surface: compare actual read-back;
do not assume it matches the submitted author or that no account email was inserted.

No helper calls a network, image/model API, external service or installer. The separate
`api-image` skill, when installed, does call the OpenAI Images API, only when invoked under
its own rules: it sends the prompt and any reference images to OpenAI and keeps a local cost ledger in
`~/.picmos/`. No hooks,
autonomous jobs, telemetry or persistence service is declared. Native image production
uses the actual host tool and the host's retention rules; this skill cannot promise
that the host stores nothing or alter account settings.

## Local side effects, only when invoked for the authorized task

- Contract, scene, state and direction helpers reduce supplied declarations in memory.
  `series_file_coverage`, inspection, comparison and bound review also read actual files.
- Preserve, crop and blend helpers read explicitly selected PNG inputs and write a new
  PNG only with the required operation/mask authorization. They do not overwrite sources.
  Derivative metadata is limited to ICC as documented; EXIF/provenance retention is not
  promised. These helpers do not segment, relight, recognize people or authenticate consent.
- Benchmark pairing reads actual images. Explicit export copies original PNG bytes,
  including their metadata, into a new local reviewer directory and creates a separate
  operator key containing source paths, hashes and A/B mapping. No remote sharing occurs.
  Original metadata or image content may reveal the condition despite neutral filenames.
- Returned records can contain local paths and hashes. Keep them in the appropriate
  project context; a checksum does not authenticate ownership, origin or a reviewer.

No face embeddings or biometric registry are created. No personal preference or identity
is automatically saved across chats. A requested persistent handoff or external placement
needs its actual storage/recipient scope and available authorized tool.

Research URLs are references, not upload destinations. Generating a local picture does
not authorize sending it to forgeMOS, Drive, an employer or another third party. This
is a bounded implementation description, not legal clearance or a complete security audit.
