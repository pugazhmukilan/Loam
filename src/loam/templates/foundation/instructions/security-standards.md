# Security Standards

## Input and Output Handling

Validate untrusted input at boundaries. Encode or parameterize output for its destination (shell, SQL, HTML, logs). Never build shell commands or queries by concatenating untrusted strings.

## Secrets Handling

Never write credentials, tokens, private keys, connection strings, or personal data into source, configuration, documentation, reports, task files, or logs. Use existing secret configuration mechanisms. If a secret is discovered in the repository, stop and report it instead of copying it elsewhere.

## Least Privilege

Request the minimum permissions and scope needed for a task. Do not broaden file system access, network access, or credentials beyond the task requirement.

## Sensitive Changes Require Approval

Ask before changing authentication, authorization, cryptography, data deletion, external network calls, or dependency trust boundaries.

## Dependency Caution

Review new dependencies for maintenance, licensing, and known vulnerabilities. Avoid unvetted scripts and remote code execution patterns.

## Verification

When a change affects security-relevant behavior, record negative-path tests and verification evidence. Follow [verification rules](verification-rules.md).
