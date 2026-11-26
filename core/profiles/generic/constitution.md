## Stack Craftsmanship (Generic)

- **Scenario Fit**: Keep the architecture right-sized for actual project scale — a clean 5-file package beats premature 6-layer ceremony; a modular monolith beats speculative microservices.
- **Configuration**: Externalize environment-specific settings via documented environment variables (`.env.example`); never commit secrets.
- **Verification**: Establish one fast, reproducible check command (`Makefile` or package script) in Slice 0.
