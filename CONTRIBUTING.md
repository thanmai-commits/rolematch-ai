# Contributing

Read AGENTS.md, the current phase gates and threat model. Reproduce a failing case with fictional data before changing behavior. Use an isolated database and a dedicated branch. Keep API documentation, migration tests and UI types aligned. Generate a new Alembic revision for schema changes and review its upgrade and downgrade before use. Never downgrade a personal database for testing.

Run the README verification commands. Include the environment, commands, results and limitations in your change description. Review dependency lock diffs and licenses. Keep examples, screenshots and logs free of private information. Contributions follow Apache-2.0.
