# Secure by design

- **SD-1** Customer addresses are personal data. Log a hashed address key, never the raw address, outside the request scope.
- **SD-2** Public endpoints are rate-limited and require an API key or OAuth client; agent traffic is identified, not blocked.
- **SD-3** Prompt-injection defense: tool inputs are validated against schemas; tool outputs never contain instructions.
- **SD-4** Dependency, secret and IaC scanning run on every pull request (SCA, secret scan, SAST).
- **SD-5** Prices and eligibility shown to a customer must come from the system of record, never from model text.
- **SD-6** Regulatory disclosures (e.g., broadband label fields) travel with every price returned to an agent.
