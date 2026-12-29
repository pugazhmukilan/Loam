# Foundation Tools

This directory holds project-specific deterministic tools and references that support the LOAM foundation, such as repository-specific check wrappers, generators, or scripts referenced by workflows and skills.

## Guidance

- Keep tools deterministic and free of hidden network or credential requirements.
- Document each tool's purpose, invocation, inputs, and expected outputs here or beside the tool.
- Prefer existing project tooling; tools in this directory must not duplicate a standard project command.
- Never store secrets or machine-specific absolute paths.
- Reference tools from workflows or task files by relative path from the project root.
