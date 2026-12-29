# Primary guidance

Research baseline: 2026-11-03. Recheck changing tool/provider/advisory details for the actual installed version and task; these sources do not authorize actions or certify an application.

- [OWASP ASVS](https://asvs.owasp.org/): versioned requirement IDs and assessed subsets; research baseline5.0.0.
- [OWASP API object authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/): principal/resource/action boundaries.
- [RFC9110 retry semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2): do not blindly repeat non-idempotent effects after an uncertain result.
- [SQL injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html): bound values and allowlisted structural choices.
- [CSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) and [HTTP headers](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html): apply controls to actual browser/content context.
- [FIRST CVSS4.0](https://www.first.org/cvss/v4.0/specification-document): prerequisites, impact and contextual metrics; do not invent a vector.
- [OSV query contract](https://google.github.io/osv.dev/post-v1-query/): exact ecosystem/package/version identity.
- [npm audit](https://docs.npmjs.com/cli/v11/commands/npm-audit/), [pip-audit security model](https://github.com/pypa/pip-audit#security-model), [govulncheck](https://pkg.go.dev/golang.org/x/vuln/cmd/govulncheck): payload, execution, coverage and exit semantics differ by tool.
- [Dependency management](https://cheatsheetseries.owasp.org/cheatsheets/Vulnerable_Dependency_Management_Cheat_Sheet.html): bounded mitigation and maintained exceptions.
- [OWASP logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) and [secret management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html): exclude sensitive payloads and manage lifecycle separately from masking.
- [GitHub secret remediation](https://docs.github.com/en/code-security/tutorials/remediate-leaked-secrets/remediating-a-leaked-secret): revocation/reissue versus history removal; [Stripe keys](https://docs.stripe.com/keys): publishable versus secret/restricted keys.
- [OWASP agent tool boundaries](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html): retrieved content does not add authority.
- [Python path semantics](https://docs.python.org/3/library/os.path.html#os.path.realpath) and [replace semantics](https://docs.python.org/3/library/os.html#os.replace): resolved identity/recovery differ from normalized text and atomic replacement.
