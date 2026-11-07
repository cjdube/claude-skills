# Repository Review Rubric

Apply every dimension to the coverage map. The lists below are prompts for investigation, not quotas for findings. Report only issues supported by repository evidence.

## Security

Start from the repository's real deployment context, trust boundaries, and data sensitivity.

- Authentication, authorization, exposed routes, privileged operations, and confirmation gates.
- Secrets, credentials, tokens, sensitive logs, configuration defaults, and file permissions.
- Data egress, privacy claims, telemetry, cloud fallbacks, and third-party integrations.
- Untrusted input from users, files, web content, APIs, messages, feeds, model output, and tool results.
- Prompt injection where models can reach tools, secrets, private data, or consequential actions.
- Command and query injection, path traversal, unsafe subprocess use, SSRF, XSS, CSRF, template injection, unsafe redirects, deserialization, and URL-scheme handling where applicable.
- State integrity under concurrent access, crashes, partial writes, retries, and duplicate delivery.
- Test isolation from production data, credentials, external services, notifications, and surviving background work.
- Dependency and supply-chain risks visible from manifests, lockfiles, install hooks, and pinned sources.

Evaluate exploitability in context. A theoretical weakness without a plausible entrypoint or protected asset is not a confirmed finding.

## Structure

Judge the implementation against repository-local architectural rules before applying general design principles.

- Module boundaries, dependency direction, layer violations, cycles, and inappropriate imports.
- Ownership of state, policy, validation, orchestration, and side effects.
- Registries, plugin maps, route tables, schemas, and other parallel structures that can drift.
- Important invariants enforced in code versus assumptions left to callers, models, comments, or operator discipline.
- Coupling, duplicated policy logic, confused responsibilities, oversized public interfaces, and hidden temporal dependencies.
- Error boundaries, degradation behavior, retry ownership, observability, and test seams.
- Background-task lifecycle, persistence conventions, migrations, and cleanup.
- Tests that cover architectural seams, failure paths, and externally visible behavior.

Recommend a structural change only when it removes a demonstrated source of defects, drift, coupling, or maintenance cost. Personal style preferences and speculative abstractions are not findings.

## Performance

Focus on workloads that matter for the repository's expected deployment and scale.

- Repeated model, database, network, filesystem, subprocess, or external API work.
- N+1 operations, avoidable serialization, excessive prompt or payload growth, and duplicated computation.
- Blocking work on request paths, event loops, polling loops, scheduled jobs, or interactive flows.
- Unbounded collections, stores, logs, queues, caches, histories, tasks, or in-memory state.
- Lock scope and contention, repeated full-store rewrites, unnecessary scans, and expensive work inside critical sections.
- Missing or ineffective timeouts, retries, backoff, batching, pagination, cancellation, and failure isolation.
- Startup cost, memory retention, resource leaks, runaway background work, and duplicate scheduled execution.
- Expensive defaults or algorithms whose cost grows poorly with realistic input size.

Use call paths, loop bounds, query shapes, data-growth behavior, measurements, or tests as evidence. When profiling or production data is needed, propose a measurement with a success threshold instead of asserting an optimization. Omit micro-optimizations without credible user-visible impact.

## Documentation accuracy

Treat prose as testable claims about the current implementation. Include repository instructions, the main README, documentation directories, configuration examples, operational guides, compatibility pointers, and other maintained prose in the discovered scope.

- Confirm that each documented capability, command, route, tool, task, integration, schedule, default, limitation, and behavior exists and matches the code and tests.
- Flag implemented behavior, operational constraints, configuration, capabilities, or risks missing from the expected documentation.
- Find stale names, broken internal links, incorrect examples, obsolete setup steps, inaccurate defaults, and wrong precedence or fallback rules.
- Verify repository-specific documentation placement, linking, and update conventions.
- Match every documented environment variable to code and every variable read or dynamically constructed in code to the configuration example. Verify defaults, aliases, precedence, and data-egress effects.
- Use the current working tree and relevant git history to find capabilities or architecture changes that did not receive corresponding documentation updates.

Verify claims against implementation and tests. Mark behavior requiring a live service or external environment as unverified rather than claiming it works.

## Cross-dimension rules

- Prefer root causes over symptom lists and assign all applicable dimensions to one finding.
- Use exact file locations. If a concern spans many files, cite the narrowest representative evidence and name the affected set.
- Distinguish confirmed defects, design risks, documentation drift, and measurement proposals.
- State what an engineer should change and how they can prove the change worked.
- Include clean coverage results; silence is not evidence that a dimension was reviewed.
