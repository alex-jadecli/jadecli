# Directory Tree: claude-assist-timescale

Generated: 2026-01-22 14:33:58
Path: /home/zhouk-ai/claude-assist-timescale/

```
/home/zhouk-ai/claude-assist-timescale/
├── pg-aiguide
│   ├── .claude-plugin
│   │   └── marketplace.json
│   ├── .github
│   │   └── workflows
│   │       ├── build-and-deploy-on-merge.yaml
│   │       ├── build-on-feature-branch.yaml
│   │       ├── deploy-feature-branch.yaml
│   │       ├── ingest-postgres-docs.yaml
│   │       ├── ingest-tiger-docs.yaml
│   │       ├── lint.yml
│   │       └── publish.yml
│   ├── docker
│   │   └── tsdb
│   │       └── 100_setup_db.sql
│   ├── ingest
│   │   ├── .python-version
│   │   ├── README.md
│   │   ├── postgres_docs.py
│   │   ├── pyproject.toml
│   │   ├── tiger_docs.py
│   │   ├── tiger_docs_config.toml
│   │   └── uv.lock
│   ├── migrations
│   │   ├── 1756387543053-initial.js
│   │   ├── 1759241172003-add-hnsw-indexes.js
│   │   ├── 1759241361471-add-version-index.js
│   │   └── 1759851009030-add-tiger-indexes.js
│   ├── skills
│   │   ├── design-postgres-tables
│   │   │   └── SKILL.md
│   │   ├── find-hypertable-candidates
│   │   │   └── SKILL.md
│   │   ├── migrate-postgres-tables-to-hypertables
│   │   │   └── SKILL.md
│   │   └── setup-timescaledb-hypertables
│   │       └── SKILL.md
│   ├── src
│   │   ├── apis
│   │   │   ├── index.ts
│   │   │   ├── kewordSearchTigerDocs.ts
│   │   │   ├── semanticSearchPostgresDocs.ts
│   │   │   └── semanticSearchTigerDocs.ts
│   │   ├── prompts
│   │   │   └── index.ts
│   │   ├── util
│   │   │   └── featureFlags.ts
│   │   ├── config.ts
│   │   ├── httpServer.ts
│   │   ├── index.ts
│   │   ├── migrate.ts
│   │   ├── serverInfo.ts
│   │   ├── stdio.ts
│   │   └── types.ts
│   ├── .dockerignore
│   ├── .env.sample
│   ├── .gitignore
│   ├── API.md
│   ├── CLAUDE.md
│   ├── DEVELOPMENT.md
│   ├── Dockerfile
│   ├── LICENSE
│   ├── NOTICE
│   ├── README.md
│   ├── biome.json
│   ├── bun
│   ├── bun.lock
│   ├── docker-compose.yml
│   ├── generate-server.json.ts
│   ├── package.json
│   ├── skills.yaml
│   └── tsconfig.json
├── pg_textsearch
│   ├── .github
│   │   ├── ISSUE_TEMPLATE
│   │   │   ├── bug_report.md
│   │   │   └── feature_request.md
│   │   └── workflows
│   │       ├── benchmark.yml
│   │       ├── ci.yml
│   │       ├── claude-code-review.yml
│   │       ├── claude.yml
│   │       ├── coverage.yml
│   │       ├── coverity.yml
│   │       ├── formatting.yml
│   │       ├── nightly-stress.yml
│   │       ├── package-release.yml
│   │       ├── pgspot.yml
│   │       ├── release.yml
│   │       ├── sanitizer-build-and-test.yml
│   │       └── upgrade-tests.yml
│   ├── benchmarks
│   │   ├── datasets
│   │   │   ├── msmarco
│   │   │   └── wikipedia
│   │   ├── expected
│   │   │   └── memory_stress_micro.out
│   │   ├── gh-pages
│   │   │   ├── comparison.html
│   │   │   ├── index.html
│   │   │   └── methodology.html
│   │   ├── runner
│   │   │   ├── extract_metrics.sh
│   │   │   ├── format_for_action.sh
│   │   │   ├── index_comparison.html
│   │   │   └── run_benchmark.sh
│   │   ├── sql
│   │   │   ├── cranfield
│   │   │   ├── memory_stress.sql
│   │   │   ├── memory_stress_micro.sql
│   │   │   └── memory_stress_small.sql
│   │   ├── .gitignore
│   │   ├── README.md
│   │   ├── run_cranfield.sh
│   │   └── run_memory_stress.sh
│   ├── images
│   │   ├── tapir_and_friends_v0.1.0.png
│   │   ├── tapir_and_friends_v0.2.0.png
│   │   ├── tapir_and_friends_v0.3.0.png
│   │   ├── tapir_and_friends_v0.4.0.png
│   │   └── tapir_and_friends_v0.5.0-dev.png
│   ├── scripts
│   │   ├── README.md
│   │   ├── generate_test_case.py
│   │   ├── package-deb.sh
│   │   └── requirements.txt
│   ├── sql
│   │   ├── pg_textsearch--0.0.1--0.0.2.sql
│   │   ├── pg_textsearch--0.0.2--0.0.3.sql
│   │   ├── pg_textsearch--0.0.3--0.0.4.sql
│   │   ├── pg_textsearch--0.0.4--0.0.5.sql
│   │   ├── pg_textsearch--0.0.5--0.1.0.sql
│   │   ├── pg_textsearch--0.1.0--0.2.0.sql
│   │   ├── pg_textsearch--0.2.0--0.3.0.sql
│   │   ├── pg_textsearch--0.3.0--0.4.0.sql
│   │   ├── pg_textsearch--0.3.0.sql
│   │   ├── pg_textsearch--0.4.0.sql
│   │   └── pg_textsearch--0.5.0-dev.sql
│   ├── src
│   │   ├── am
│   │   │   ├── am.h
│   │   │   ├── build.c
│   │   │   ├── handler.c
│   │   │   ├── scan.c
│   │   │   └── vacuum.c
│   │   ├── debug
│   │   │   ├── dump.c
│   │   │   └── dump.h
│   │   ├── memtable
│   │   │   ├── memtable.c
│   │   │   ├── memtable.h
│   │   │   ├── posting.c
│   │   │   ├── posting.h
│   │   │   ├── scan.c
│   │   │   ├── scan.h
│   │   │   ├── source.c
│   │   │   ├── source.h
│   │   │   ├── stringtable.c
│   │   │   └── stringtable.h
│   │   ├── planner
│   │   │   ├── cost.c
│   │   │   ├── cost.h
│   │   │   ├── hooks.c
│   │   │   └── hooks.h
│   │   ├── query
│   │   │   ├── bmw.c
│   │   │   ├── bmw.h
│   │   │   ├── score.c
│   │   │   └── score.h
│   │   ├── segment
│   │   │   ├── compression.c
│   │   │   ├── compression.h
│   │   │   ├── dictionary.c
│   │   │   ├── dictionary.h
│   │   │   ├── docmap.c
│   │   │   ├── docmap.h
│   │   │   ├── fieldnorm.h
│   │   │   ├── merge.c
│   │   │   ├── merge.h
│   │   │   ├── pagemapper.h
│   │   │   ├── scan.c
│   │   │   ├── segment.c
│   │   │   └── segment.h
│   │   ├── state
│   │   │   ├── limit.c
│   │   │   ├── limit.h
│   │   │   ├── metapage.c
│   │   │   ├── metapage.h
│   │   │   ├── registry.c
│   │   │   ├── registry.h
│   │   │   ├── state.c
│   │   │   └── state.h
│   │   ├── types
│   │   │   ├── query.c
│   │   │   ├── query.h
│   │   │   ├── vector.c
│   │   │   └── vector.h
│   │   ├── constants.h
│   │   ├── mod.c
│   │   ├── source.c
│   │   └── source.h
│   ├── test
│   │   ├── expected
│   │   │   ├── aerodocs.out
│   │   │   ├── aerodocs_1.out
│   │   │   ├── basic.out
│   │   │   ├── binary_io.out
│   │   │   ├── bmw.out
│   │   │   ├── compression.out
│   │   │   ├── coverage.out
│   │   │   ├── deletion.out
│   │   │   ├── dropped.out
│   │   │   ├── empty.out
│   │   │   ├── implicit.out
│   │   │   ├── index.out
│   │   │   ├── index_1.out
│   │   │   ├── inheritance.out
│   │   │   ├── limits.out
│   │   │   ├── limits_1.out
│   │   │   ├── lock.out
│   │   │   ├── manyterms.out
│   │   │   ├── memory.out
│   │   │   ├── merge.out
│   │   │   ├── mixed.out
│   │   │   ├── partitioned.out
│   │   │   ├── partitioned_1.out
│   │   │   ├── partitioned_many.out
│   │   │   ├── queries.out
│   │   │   ├── schema.out
│   │   │   ├── scoring1.out
│   │   │   ├── scoring2.out
│   │   │   ├── scoring3.out
│   │   │   ├── scoring4.out
│   │   │   ├── scoring5.out
│   │   │   ├── scoring6.out
│   │   │   ├── segment.out
│   │   │   ├── segment_integrity.out
│   │   │   ├── strings.out
│   │   │   ├── unlogged_index.out
│   │   │   ├── unsupported.out
│   │   │   ├── unsupported_1.out
│   │   │   ├── updates.out
│   │   │   ├── vacuum.out
│   │   │   ├── vector.out
│   │   │   └── wand.out
│   │   ├── scripts
│   │   │   ├── concurrency.sh
│   │   │   ├── recovery.sh
│   │   │   ├── segment.sh
│   │   │   └── stress.sh
│   │   ├── sql
│   │   │   ├── aerodocs.sql
│   │   │   ├── basic.sql
│   │   │   ├── binary_io.sql
│   │   │   ├── bmw.sql
│   │   │   ├── compression.sql
│   │   │   ├── coverage.sql
│   │   │   ├── deletion.sql
│   │   │   ├── dropped.sql
│   │   │   ├── empty.sql
│   │   │   ├── implicit.sql
│   │   │   ├── index.sql
│   │   │   ├── inheritance.sql
│   │   │   ├── limits.sql
│   │   │   ├── lock.sql
│   │   │   ├── manyterms.sql
│   │   │   ├── memory.sql
│   │   │   ├── merge.sql
│   │   │   ├── mixed.sql
│   │   │   ├── partitioned.sql
│   │   │   ├── partitioned_many.sql
│   │   │   ├── queries.sql
│   │   │   ├── schema.sql
│   │   │   ├── scoring1.sql
│   │   │   ├── scoring2.sql
│   │   │   ├── scoring3.sql
│   │   │   ├── scoring4.sql
│   │   │   ├── scoring5.sql
│   │   │   ├── scoring6.sql
│   │   │   ├── segment.sql
│   │   │   ├── segment_integrity.sql
│   │   │   ├── strings.sql
│   │   │   ├── unlogged_index.sql
│   │   │   ├── unsupported.sql
│   │   │   ├── updates.sql
│   │   │   ├── vacuum.sql
│   │   │   ├── validation.sql
│   │   │   ├── vector.sql
│   │   │   └── wand.sql
│   │   ├── README.md
│   │   ├── lsan.supp
│   │   ├── postgres-asan-instrumentation-PG18GE.patch
│   │   └── postgres-asan-instrumentation.patch
│   ├── .clang-format
│   ├── .clang-format-ignore
│   ├── .codecov.yml
│   ├── .gitignore
│   ├── .pre-commit-config.yaml
│   ├── CHANGELOG.md
│   ├── CLAUDE.md
│   ├── CONTRIBUTING.md
│   ├── LICENSE
│   ├── Makefile
│   ├── NOTICE
│   ├── OPTIMIZATION_ROADMAP.md
│   ├── README.md
│   ├── RELEASING.md
│   ├── ROADMAP.md
│   ├── SECURITY.md
│   └── pg_textsearch.control
├── pgvectorscale
│   ├── .cargo
│   │   └── config.toml
│   ├── .github
│   │   ├── ISSUE_TEMPLATE
│   │   │   ├── bug_report.yml
│   │   │   ├── config.yml
│   │   │   └── feature_request.yml
│   │   ├── actions
│   │   │   ├── install-packages
│   │   │   ├── install-pgrx
│   │   │   ├── install-pgvector
│   │   │   └── install-postgres
│   │   ├── workflows
│   │   │   ├── code_checks.yml
│   │   │   ├── deb-packager.yaml
│   │   │   ├── pgrx_test.yaml
│   │   │   ├── python_tests.yml
│   │   │   └── shellcheck.yaml
│   │   ├── CODEOWNERS
│   │   └── CODE_OF_CONDUCT.md
│   ├── pgvectorscale
│   │   ├── benches
│   │   │   ├── distance.rs
│   │   │   └── lsr.rs
│   │   ├── pgvectorscale_derive
│   │   │   ├── src
│   │   │   └── Cargo.toml
│   │   ├── sql
│   │   │   ├── timescale_vector--0.0.1--0.0.2.sql
│   │   │   ├── vectorscale--0.0.2--0.2.0.sql
│   │   │   ├── vectorscale--0.0.2--0.3.0.sql -> vectorscale--0.2.0--0.3.0.sql
│   │   │   ├── vectorscale--0.0.2--0.4.0.sql -> vectorscale--0.3.0--0.4.0.sql
│   │   │   ├── vectorscale--0.0.2--0.5.0.sql -> vectorscale--0.4.0--0.5.0.sql
│   │   │   ├── vectorscale--0.0.2--0.5.1.sql -> vectorscale--0.5.0--0.5.1.sql
│   │   │   ├── vectorscale--0.0.2--0.6.0.sql -> vectorscale--0.5.1--0.6.0.sql
│   │   │   ├── vectorscale--0.0.2--0.7.0.sql -> vectorscale--0.6.0--0.7.0.sql
│   │   │   ├── vectorscale--0.0.2--0.7.1.sql -> vectorscale--0.7.0--0.7.1.sql
│   │   │   ├── vectorscale--0.0.2--0.8.0.sql -> vectorscale--0.7.1--0.8.0.sql
│   │   │   ├── vectorscale--0.0.2--0.9.0.sql -> vectorscale--0.8.0--0.9.0.sql
│   │   │   ├── vectorscale--0.1.0--0.7.1.sql -> vectorscale--0.7.0--0.7.1.sql
│   │   │   ├── vectorscale--0.1.0--0.9.0.sql -> vectorscale--0.8.0--0.9.0.sql
│   │   │   ├── vectorscale--0.2.0--0.3.0.sql
│   │   │   ├── vectorscale--0.2.0--0.4.0.sql -> vectorscale--0.3.0--0.4.0.sql
│   │   │   ├── vectorscale--0.2.0--0.5.0.sql -> vectorscale--0.4.0--0.5.0.sql
│   │   │   ├── vectorscale--0.2.0--0.5.1.sql -> vectorscale--0.5.0--0.5.1.sql
│   │   │   ├── vectorscale--0.2.0--0.6.0.sql -> vectorscale--0.5.1--0.6.0.sql
│   │   │   ├── vectorscale--0.2.0--0.7.0.sql -> vectorscale--0.6.0--0.7.0.sql
│   │   │   ├── vectorscale--0.2.0--0.7.1.sql -> vectorscale--0.7.0--0.7.1.sql
│   │   │   ├── vectorscale--0.2.0--0.8.0.sql -> vectorscale--0.7.1--0.8.0.sql
│   │   │   ├── vectorscale--0.2.0--0.9.0.sql -> vectorscale--0.8.0--0.9.0.sql
│   │   │   ├── vectorscale--0.3.0--0.4.0.sql
│   │   │   ├── vectorscale--0.3.0--0.5.0.sql -> vectorscale--0.4.0--0.5.0.sql
│   │   │   ├── vectorscale--0.3.0--0.5.1.sql -> vectorscale--0.5.0--0.5.1.sql
│   │   │   ├── vectorscale--0.3.0--0.6.0.sql -> vectorscale--0.5.1--0.6.0.sql
│   │   │   ├── vectorscale--0.3.0--0.7.0.sql -> vectorscale--0.6.0--0.7.0.sql
│   │   │   ├── vectorscale--0.3.0--0.7.1.sql -> vectorscale--0.7.0--0.7.1.sql
│   │   │   ├── vectorscale--0.3.0--0.8.0.sql -> vectorscale--0.7.1--0.8.0.sql
│   │   │   ├── vectorscale--0.3.0--0.9.0.sql -> vectorscale--0.8.0--0.9.0.sql
│   │   │   ├── vectorscale--0.4.0--0.5.0.sql
│   │   │   ├── vectorscale--0.4.0--0.5.1.sql -> vectorscale--0.5.0--0.5.1.sql
│   │   │   ├── vectorscale--0.4.0--0.6.0.sql -> vectorscale--0.5.1--0.6.0.sql
│   │   │   ├── vectorscale--0.4.0--0.7.0.sql -> vectorscale--0.6.0--0.7.0.sql
│   │   │   ├── vectorscale--0.4.0--0.7.1.sql -> vectorscale--0.7.0--0.7.1.sql
│   │   │   ├── vectorscale--0.4.0--0.8.0.sql -> vectorscale--0.7.1--0.8.0.sql
│   │   │   ├── vectorscale--0.4.0--0.9.0.sql -> vectorscale--0.8.0--0.9.0.sql
│   │   │   ├── vectorscale--0.5.0--0.5.1.sql
│   │   │   ├── vectorscale--0.5.0--0.6.0.sql -> vectorscale--0.5.1--0.6.0.sql
│   │   │   ├── vectorscale--0.5.0--0.7.0.sql -> vectorscale--0.6.0--0.7.0.sql
│   │   │   ├── vectorscale--0.5.0--0.7.1.sql -> vectorscale--0.7.0--0.7.1.sql
│   │   │   ├── vectorscale--0.5.0--0.8.0.sql -> vectorscale--0.7.1--0.8.0.sql
│   │   │   ├── vectorscale--0.5.0--0.9.0.sql -> vectorscale--0.8.0--0.9.0.sql
│   │   │   ├── vectorscale--0.5.1--0.6.0.sql
│   │   │   ├── vectorscale--0.5.1--0.7.0.sql -> vectorscale--0.6.0--0.7.0.sql
│   │   │   ├── vectorscale--0.5.1--0.7.1.sql -> vectorscale--0.7.0--0.7.1.sql
│   │   │   ├── vectorscale--0.5.1--0.8.0.sql -> vectorscale--0.7.1--0.8.0.sql
│   │   │   ├── vectorscale--0.5.1--0.9.0.sql -> vectorscale--0.8.0--0.9.0.sql
│   │   │   ├── vectorscale--0.6.0--0.7.0.sql
│   │   │   ├── vectorscale--0.6.0--0.7.1.sql -> vectorscale--0.7.0--0.7.1.sql
│   │   │   ├── vectorscale--0.6.0--0.8.0.sql -> vectorscale--0.7.1--0.8.0.sql
│   │   │   ├── vectorscale--0.6.0--0.9.0.sql -> vectorscale--0.8.0--0.9.0.sql
│   │   │   ├── vectorscale--0.7.0--0.7.1.sql
│   │   │   ├── vectorscale--0.7.0--0.8.0.sql -> vectorscale--0.7.1--0.8.0.sql
│   │   │   ├── vectorscale--0.7.0--0.9.0.sql -> vectorscale--0.8.0--0.9.0.sql
│   │   │   ├── vectorscale--0.7.1--0.8.0.sql
│   │   │   ├── vectorscale--0.7.1--0.9.0.sql -> vectorscale--0.8.0--0.9.0.sql
│   │   │   └── vectorscale--0.8.0--0.9.0.sql
│   │   ├── src
│   │   │   ├── access_method
│   │   │   ├── bin
│   │   │   ├── util
│   │   │   └── lib.rs
│   │   ├── .gitignore
│   │   ├── Cargo.toml
│   │   └── vectorscale.control
│   ├── scripts
│   │   ├── package-deb.sh
│   │   ├── requirements.txt
│   │   └── run-python-tests.sh
│   ├── target
│   │   ├── debug
│   │   │   ├── .fingerprint
│   │   │   ├── deps
│   │   │   ├── examples
│   │   │   ├── incremental
│   │   │   └── .cargo-lock
│   │   ├── tmp
│   │   ├── .rustc_info.json
│   │   └── CACHEDIR.TAG
│   ├── tests
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── requirements.txt
│   │   ├── test_basic_operations.py
│   │   └── test_concurrent_inserts.py
│   ├── .dockerignore
│   ├── .gitignore
│   ├── .pre-commit-config.yaml
│   ├── CONTRIBUTING.md
│   ├── Cargo.lock
│   ├── Cargo.toml
│   ├── DEVELOPMENT.md
│   ├── LICENSE
│   ├── Makefile
│   ├── NOTICE
│   ├── README.md
│   └── TESTING.md
├── tiger-cli
│   ├── .github
│   │   └── workflows
│   │       ├── release.yml
│   │       └── test.yml
│   ├── cmd
│   │   └── tiger
│   │       └── main.go
│   ├── docs
│   │   ├── CODE_REVIEW.md
│   │   ├── DECISIONS.md
│   │   ├── development.md
│   │   └── mcp_feedback.md
│   ├── internal
│   │   └── tiger
│   │       ├── analytics
│   │       ├── api
│   │       ├── cmd
│   │       ├── common
│   │       ├── config
│   │       ├── logging
│   │       ├── mcp
│   │       ├── util
│   │       └── version
│   ├── pkg
│   │   └── mcpinstall
│   │       └── install.go
│   ├── scripts
│   │   ├── completions.sh
│   │   ├── install.ps1
│   │   ├── install.sh
│   │   └── test-integration.sh
│   ├── specs
│   │   ├── needed_api_changes.md
│   │   ├── oauth.md
│   │   ├── spec.md
│   │   ├── spec_after_oauth.md
│   │   ├── spec_future.md
│   │   └── spec_mcp.md
│   ├── .env.sample
│   ├── .gitignore
│   ├── .goreleaser.yaml
│   ├── CLAUDE.md
│   ├── Dockerfile
│   ├── LICENSE
│   ├── NOTICE
│   ├── README.md
│   ├── docker-compose.yaml
│   ├── go.mod
│   ├── go.sum
│   ├── openapi.yaml
│   ├── server-template.json
│   └── tools.go
├── tiger-eon
│   ├── .vscode
│   │   ├── extensions.json
│   │   ├── launch.json
│   │   └── settings.json
│   ├── docs
│   │   ├── mcp-config.md
│   │   └── prompts.md
│   ├── images
│   │   ├── github-mcp.png
│   │   └── slack-synthesize.png
│   ├── scripts
│   │   ├── config
│   │   │   ├── anthropic.ts
│   │   │   ├── config.test.ts
│   │   │   ├── config.ts
│   │   │   ├── db.ts
│   │   │   ├── github.ts
│   │   │   ├── index.ts
│   │   │   ├── linear.ts
│   │   │   ├── logfire.ts
│   │   │   └── slack.ts
│   │   ├── utils
│   │   │   ├── config.test.ts
│   │   │   ├── config.ts
│   │   │   ├── db.ts
│   │   │   ├── docker.ts
│   │   │   ├── file.ts
│   │   │   ├── log.ts
│   │   │   ├── services.ts
│   │   │   ├── string.test.ts
│   │   │   ├── string.ts
│   │   │   └── type.ts
│   │   ├── run.ts
│   │   ├── setup.ts
│   │   ├── tiger.ts
│   │   ├── tiger_cli_setup.sh
│   │   ├── types.ts
│   │   └── utils.ts
│   ├── .env.sample
│   ├── .gitignore
│   ├── .prettierignore
│   ├── .prettierrc.mjs
│   ├── LICENSE
│   ├── NOTICE
│   ├── README.md
│   ├── bun
│   ├── docker-compose.yml
│   ├── import-slack.sh
│   ├── jest.config.js
│   ├── mcp_config.json.sample
│   ├── package.json
│   ├── setup
│   └── tsconfig.json
├── timescaledb
│   ├── .github
│   │   ├── ISSUE_TEMPLATE
│   │   │   ├── bug_report.yml
│   │   │   ├── config.yml
│   │   │   ├── enhancement.yml
│   │   │   └── feature.yml
│   │   ├── PULL_REQUEST_TEMPLATE
│   │   │   └── pull_request_template.md
│   │   ├── scripts
│   │   │   └── claude-analyze-failures.sh
│   │   ├── workflows
│   │   │   ├── abi.yaml
│   │   │   ├── apt-installcheck.yaml
│   │   │   ├── apt-packages.yaml
│   │   │   ├── backport-trigger.yaml
│   │   │   ├── backport.yaml
│   │   │   ├── catalog-updates-check.yaml
│   │   │   ├── changelog-check.yaml
│   │   │   ├── coccinelle.yaml
│   │   │   ├── code_style.yaml
│   │   │   ├── coverity.yaml
│   │   │   ├── docker-images.yaml
│   │   │   ├── extras-diagnostic.yaml
│   │   │   ├── homebrew.yaml
│   │   │   ├── issue-handling.yaml
│   │   │   ├── label-handling.yaml
│   │   │   ├── label-released-prs.yaml
│   │   │   ├── libfuzzer.yaml
│   │   │   ├── linux-32bit-build-and-test-ignored.yaml
│   │   │   ├── linux-32bit-build-and-test.yaml
│   │   │   ├── linux-build-and-test-ignored.yaml
│   │   │   ├── linux-build-and-test.yaml
│   │   │   ├── loader_check.yml
│   │   │   ├── memory-tests.yaml
│   │   │   ├── nightly_cloud_smoke_test.yaml
│   │   │   ├── pg_ladybug.yaml
│   │   │   ├── pg_upgrade-test.yaml
│   │   │   ├── pgspot.yaml
│   │   │   ├── pr-approvals.yaml
│   │   │   ├── pr-handling.yaml
│   │   │   ├── pr-validation.yaml
│   │   │   ├── prerelease-sanity.yaml
│   │   │   ├── release_build_packages.yml
│   │   │   ├── release_feature_freeze_ceremony.yaml
│   │   │   ├── release_post_release_ceremony.yaml
│   │   │   ├── rpm-packages.yaml
│   │   │   ├── sanitizer-build-and-test.yaml
│   │   │   ├── shellcheck-ignored.yaml
│   │   │   ├── shellcheck.yaml
│   │   │   ├── snapshot-abi.yaml
│   │   │   ├── sqlsmith.yaml
│   │   │   ├── stalebot.yaml
│   │   │   ├── trigger-package-tests.yaml
│   │   │   ├── trigger-prerelease-tests.yaml
│   │   │   ├── update-test.yaml
│   │   │   ├── windows-build-and-test-ignored.yaml
│   │   │   ├── windows-build-and-test.yaml
│   │   │   └── windows-packages.yaml
│   │   ├── CODE_OF_CONDUCT.md
│   │   ├── ci_settings.py
│   │   ├── codespell-ignore-words
│   │   ├── gh_config_reader.py
│   │   └── gh_matrix_builder.py
│   ├── .unreleased
│   │   ├── default-compress
│   │   ├── join-planning
│   │   ├── no-aggregates
│   │   ├── pr_8710
│   │   ├── pr_8777
│   │   ├── pr_8859
│   │   ├── pr_8986
│   │   ├── pr_8989
│   │   ├── pr_8990
│   │   ├── pr_9007
│   │   ├── pr_9016
│   │   ├── pr_9017
│   │   ├── pr_9022
│   │   ├── pr_9024
│   │   ├── pr_9031
│   │   ├── pr_9032
│   │   ├── pr_9033
│   │   ├── pr_9038
│   │   ├── pr_9045
│   │   ├── pr_9046
│   │   ├── pr_9056
│   │   ├── pr_9058
│   │   ├── pr_9059
│   │   ├── pr_9061
│   │   ├── pr_9069
│   │   ├── pr_9074
│   │   ├── pr_9085
│   │   ├── pr_9088
│   │   ├── pr_9090
│   │   ├── pr_9102
│   │   ├── pr_9103
│   │   ├── pr_9111
│   │   ├── pr_9113
│   │   └── pr_9120
│   ├── cmake
│   │   ├── GenerateScripts.cmake
│   │   ├── GenerateTestSchedule.cmake
│   │   ├── GitCommands.cmake
│   │   └── ScriptFiles.cmake
│   ├── coccinelle
│   │   ├── README.md
│   │   ├── attrnumbergetattroffset.cocci
│   │   ├── bms_result.cocci
│   │   ├── hash_create.cocci
│   │   ├── heap_freetuple.cocci
│   │   ├── hypertable_cache.cocci
│   │   ├── hypertable_cache2.cocci
│   │   ├── mcxt.cocci
│   │   ├── namedata.cocci
│   │   └── oidisvalid.cocci
│   ├── coverage
│   │   ├── CMakeLists.txt
│   │   └── README.md
│   ├── docs
│   │   ├── BuildSource.md
│   │   ├── MultiNodeDeprecation.md
│   │   └── StyleGuide.md
│   ├── scripts
│   │   ├── changelog
│   │   │   ├── generate.sh
│   │   │   └── template.rfc822
│   │   ├── githooks
│   │   │   ├── .gitignore
│   │   │   ├── commit_msg.py
│   │   │   └── commit_msg_tests.py
│   │   ├── release
│   │   │   ├── build_post_release_artefacts.sh
│   │   │   ├── build_release_artefacts.sh
│   │   │   ├── create_minor_release_branch.sh
│   │   │   └── ready_fork_for_commit.sh
│   │   ├── suppressions
│   │   │   ├── README.md
│   │   │   ├── suppr_asan.txt
│   │   │   ├── suppr_leak.txt
│   │   │   └── suppr_ub.txt
│   │   ├── CMakeLists.txt
│   │   ├── backport.py
│   │   ├── bundle_coredumps.sh
│   │   ├── c_license_header-apache.h
│   │   ├── c_license_header-timescale.h
│   │   ├── check_changelog_format.py
│   │   ├── check_file_license.sh
│   │   ├── check_license.sh
│   │   ├── check_license_all.sh
│   │   ├── check_missing_gitignore_for_template_tests.sh
│   │   ├── check_orphaned_test_output_files.sh
│   │   ├── check_sql_script.py
│   │   ├── check_unnecessary_template_tests.sh
│   │   ├── check_unreferenced_files.sh
│   │   ├── check_updates.py
│   │   ├── clang_format_all.sh
│   │   ├── clang_format_wrapper.sh
│   │   ├── cmake_format_all.sh
│   │   ├── coccinelle.sh
│   │   ├── delete_released_change_logs.sh
│   │   ├── docker-build.sh
│   │   ├── docker-run-tests.sh
│   │   ├── dump_meta_data.sql
│   │   ├── export_prefix_check.sh.in
│   │   ├── label-released.py
│   │   ├── license_apache.spec
│   │   ├── license_tsl.spec
│   │   ├── memory_leaks.sql
│   │   ├── out_of_order_random_direct.sql
│   │   ├── perltidy_format_all.sh
│   │   ├── run_sql.sh
│   │   ├── shellcheck-ci.sh
│   │   ├── sql_license_apache.sql
│   │   ├── sql_license_tsl.sql
│   │   ├── test_downgrade.sh
│   │   ├── test_license.sql
│   │   ├── test_memory_spikes.py
│   │   ├── test_pg_upgrade.py
│   │   ├── test_regressions.sh
│   │   ├── test_sanitizers.sh
│   │   ├── test_update_from_version.sh
│   │   ├── test_update_smoke.sh
│   │   ├── test_updates.sh
│   │   ├── ts_dump.sh
│   │   ├── ts_restore.sh
│   │   └── upload_ci_stats.sh
│   ├── sql
│   │   ├── pre_install
│   │   │   ├── cache.sql
│   │   │   ├── insert_data.sql
│   │   │   ├── schemas.sql
│   │   │   ├── tables.sql
│   │   │   ├── types.functions.sql
│   │   │   ├── types.post.sql
│   │   │   └── types.pre.sql
│   │   ├── updates
│   │   │   ├── 2.10.0--2.9.3.sql
│   │   │   ├── 2.10.1--2.10.0.sql
│   │   │   ├── 2.10.1--2.10.2.sql
│   │   │   ├── 2.10.2--2.10.1.sql
│   │   │   ├── 2.10.2--2.10.3.sql
│   │   │   ├── 2.10.3--2.10.2.sql
│   │   │   ├── 2.10.3--2.11.0.sql
│   │   │   ├── 2.11.0--2.10.3.sql
│   │   │   ├── 2.11.0--2.11.1.sql
│   │   │   ├── 2.11.1--2.11.0.sql
│   │   │   ├── 2.11.1--2.11.2.sql
│   │   │   ├── 2.11.2--2.11.1.sql
│   │   │   ├── 2.11.2--2.12.0.sql
│   │   │   ├── 2.12.0--2.11.2.sql
│   │   │   ├── 2.12.0-2.12.1.sql
│   │   │   ├── 2.12.1--2.12.0.sql
│   │   │   ├── 2.12.1--2.12.2.sql
│   │   │   ├── 2.12.2--2.12.1.sql
│   │   │   ├── 2.12.2--2.13.0.sql
│   │   │   ├── 2.13.0--2.12.2.sql
│   │   │   ├── 2.13.0--2.13.1.sql
│   │   │   ├── 2.13.1--2.13.0.sql
│   │   │   ├── 2.13.1--2.14.0.sql
│   │   │   ├── 2.14.0--2.13.1.sql
│   │   │   ├── 2.14.0--2.14.1.sql
│   │   │   ├── 2.14.1--2.14.0.sql
│   │   │   ├── 2.14.1--2.14.2.sql
│   │   │   ├── 2.14.2--2.14.1.sql
│   │   │   ├── 2.14.2--2.15.0.sql
│   │   │   ├── 2.15.0--2.14.2.sql
│   │   │   ├── 2.15.0--2.15.1.sql
│   │   │   ├── 2.15.1--2.15.0.sql
│   │   │   ├── 2.15.1--2.15.2.sql
│   │   │   ├── 2.15.2--2.15.1.sql
│   │   │   ├── 2.15.2--2.15.3.sql
│   │   │   ├── 2.15.3--2.15.2.sql
│   │   │   ├── 2.15.3--2.16.0.sql
│   │   │   ├── 2.16.0--2.15.3.sql
│   │   │   ├── 2.16.0--2.16.1.sql
│   │   │   ├── 2.16.1--2.16.0.sql
│   │   │   ├── 2.16.1--2.17.0.sql
│   │   │   ├── 2.17.0--2.16.1.sql
│   │   │   ├── 2.17.0--2.17.1.sql
│   │   │   ├── 2.17.1--2.17.0.sql
│   │   │   ├── 2.17.1--2.17.2.sql
│   │   │   ├── 2.17.2--2.17.1.sql
│   │   │   ├── 2.17.2--2.18.0.sql
│   │   │   ├── 2.18.0--2.17.2.sql
│   │   │   ├── 2.18.0--2.18.1.sql
│   │   │   ├── 2.18.1--2.18.0.sql
│   │   │   ├── 2.18.1--2.18.2.sql
│   │   │   ├── 2.18.2--2.18.1.sql
│   │   │   ├── 2.18.2--2.19.0.sql
│   │   │   ├── 2.19.0--2.18.2.sql
│   │   │   ├── 2.19.0--2.19.1.sql
│   │   │   ├── 2.19.1--2.19.0.sql
│   │   │   ├── 2.19.1--2.19.2.sql
│   │   │   ├── 2.19.2--2.19.1.sql
│   │   │   ├── 2.19.2--2.19.3.sql
│   │   │   ├── 2.19.3--2.19.2.sql
│   │   │   ├── 2.19.3--2.20.0.sql
│   │   │   ├── 2.20.0--2.19.3.sql
│   │   │   ├── 2.20.0--2.20.1.sql
│   │   │   ├── 2.20.1--2.20.0.sql
│   │   │   ├── 2.20.1--2.20.2.sql
│   │   │   ├── 2.20.2--2.20.1.sql
│   │   │   ├── 2.20.2--2.20.3.sql
│   │   │   ├── 2.20.3--2.20.2.sql
│   │   │   ├── 2.20.3--2.21.0.sql
│   │   │   ├── 2.21.0--2.20.3.sql
│   │   │   ├── 2.21.0--2.21.1.sql
│   │   │   ├── 2.21.1--2.21.0.sql
│   │   │   ├── 2.21.1--2.21.2.sql
│   │   │   ├── 2.21.2--2.21.1.sql
│   │   │   ├── 2.21.2--2.21.3.sql
│   │   │   ├── 2.21.3--2.21.2.sql
│   │   │   ├── 2.21.3--2.21.4.sql
│   │   │   ├── 2.21.4--2.22.0.sql
│   │   │   ├── 2.22.0--2.21.3.sql
│   │   │   ├── 2.22.0--2.22.1.sql
│   │   │   ├── 2.22.1--2.22.0.sql
│   │   │   ├── 2.22.1--2.23.0.sql
│   │   │   ├── 2.23.0--2.22.1.sql
│   │   │   ├── 2.23.0--2.23.1.sql
│   │   │   ├── 2.23.1--2.23.0.sql
│   │   │   ├── 2.23.1--2.24.0.sql
│   │   │   ├── 2.24.0--2.23.1.sql
│   │   │   ├── 2.9.0--2.8.1.sql
│   │   │   ├── 2.9.0--2.9.1.sql
│   │   │   ├── 2.9.1--2.9.0.sql
│   │   │   ├── 2.9.1--2.9.2.sql
│   │   │   ├── 2.9.2--2.9.1.sql
│   │   │   ├── 2.9.2--2.9.3.sql
│   │   │   ├── 2.9.3--2.10.0.sql
│   │   │   ├── 2.9.3--2.9.2.sql
│   │   │   ├── README.md
│   │   │   ├── latest-dev.sql
│   │   │   ├── post-update.sql
│   │   │   ├── pre-update.sql
│   │   │   ├── pre-version-change.sql
│   │   │   ├── reverse-dev.sql
│   │   │   ├── set_post_update_stage.sql
│   │   │   ├── unset_update_stage.sql
│   │   │   └── version_check.sql
│   │   ├── CMakeLists.txt
│   │   ├── bgw_scheduler.sql
│   │   ├── bgw_startup.sql
│   │   ├── bookend.sql
│   │   ├── cagg_migrate.sql
│   │   ├── cagg_utils.sql
│   │   ├── cat.cmake
│   │   ├── chunk.sql
│   │   ├── chunk_constraint.sql
│   │   ├── comment_apache.sql
│   │   ├── comment_tsl.sql
│   │   ├── compat.sql
│   │   ├── compression.sql
│   │   ├── compression_defaults.sql
│   │   ├── ddl_api.sql
│   │   ├── ddl_triggers.sql
│   │   ├── debug_build_utils.sql
│   │   ├── debug_utils.sql
│   │   ├── gapfill.sql
│   │   ├── histogram.sql
│   │   ├── hypertable.sql
│   │   ├── job_api.sql
│   │   ├── job_stat_history_log_retention.sql
│   │   ├── maintenance_utils.sql
│   │   ├── metadata.sql
│   │   ├── notice.sql
│   │   ├── osm_api.sql
│   │   ├── partitioning.sql
│   │   ├── policy_api.sql
│   │   ├── policy_internal.sql
│   │   ├── restoring.sql
│   │   ├── size_utils.sql
│   │   ├── sparse_index.sql
│   │   ├── time_bucket.sql
│   │   ├── time_bucket_ng.sql
│   │   ├── util_internal_table_ddl.sql
│   │   ├── util_time.sql
│   │   ├── uuidv7.sql
│   │   ├── version.sql
│   │   ├── views.sql
│   │   ├── views_experimental.sql
│   │   ├── with_telemetry.sql
│   │   └── without_telemetry.sql
│   ├── src
│   │   ├── adts
│   │   │   ├── README.md
│   │   │   ├── bit_array.h
│   │   │   ├── bit_array_impl.h
│   │   │   ├── char_vec.h
│   │   │   ├── uint64_vec.h
│   │   │   └── vec.h
│   │   ├── bgw
│   │   │   ├── CMakeLists.txt
│   │   │   ├── README.md
│   │   │   ├── job.c
│   │   │   ├── job.h
│   │   │   ├── job_stat.c
│   │   │   ├── job_stat.h
│   │   │   ├── job_stat_history.c
│   │   │   ├── job_stat_history.h
│   │   │   ├── launcher_interface.c
│   │   │   ├── launcher_interface.h
│   │   │   ├── scheduler.c
│   │   │   ├── scheduler.h
│   │   │   ├── timer.c
│   │   │   ├── timer.h
│   │   │   └── worker.h
│   │   ├── bgw_policy
│   │   │   ├── CMakeLists.txt
│   │   │   ├── chunk_stats.c
│   │   │   ├── chunk_stats.h
│   │   │   ├── policy.c
│   │   │   └── policy.h
│   │   ├── compat
│   │   │   ├── CMakeLists.txt
│   │   │   ├── compat-msvc-enter.h
│   │   │   ├── compat-msvc-exit.h
│   │   │   └── compat.h
│   │   ├── import
│   │   │   ├── CMakeLists.txt
│   │   │   ├── allpaths.c
│   │   │   ├── allpaths.h
│   │   │   ├── heapswap.c
│   │   │   ├── heapswap.h
│   │   │   ├── list.c
│   │   │   ├── list.h
│   │   │   ├── planner.c
│   │   │   ├── planner.h
│   │   │   ├── ts_explain.c
│   │   │   └── ts_explain.h
│   │   ├── loader
│   │   │   ├── CMakeLists.txt
│   │   │   ├── README.md
│   │   │   ├── bgw_counter.c
│   │   │   ├── bgw_counter.h
│   │   │   ├── bgw_interface.c
│   │   │   ├── bgw_interface.h
│   │   │   ├── bgw_launcher.c
│   │   │   ├── bgw_launcher.h
│   │   │   ├── bgw_message_queue.c
│   │   │   ├── bgw_message_queue.h
│   │   │   ├── function_telemetry.c
│   │   │   ├── function_telemetry.h
│   │   │   ├── loader.c
│   │   │   ├── loader.h
│   │   │   ├── lwlocks.c
│   │   │   └── lwlocks.h
│   │   ├── net
│   │   │   ├── CMakeLists.txt
│   │   │   ├── conn.c
│   │   │   ├── conn.h
│   │   │   ├── conn_internal.h
│   │   │   ├── conn_plain.c
│   │   │   ├── conn_plain.h
│   │   │   ├── conn_ssl.c
│   │   │   ├── http.c
│   │   │   ├── http.h
│   │   │   ├── http_request.c
│   │   │   └── http_response.c
│   │   ├── nodes
│   │   │   ├── chunk_append
│   │   │   ├── constraint_aware_append
│   │   │   ├── CMakeLists.txt
│   │   │   ├── modify_hypertable.c
│   │   │   ├── modify_hypertable.h
│   │   │   ├── modify_hypertable_exec.c
│   │   │   └── vector_agg.h
│   │   ├── planner
│   │   │   ├── CMakeLists.txt
│   │   │   ├── agg_bookend.c
│   │   │   ├── constify_now.c
│   │   │   ├── constraint_cleanup.c
│   │   │   ├── expand_hypertable.c
│   │   │   ├── planner.c
│   │   │   ├── planner.h
│   │   │   └── space_constraint.c
│   │   ├── telemetry
│   │   │   ├── CMakeLists.txt
│   │   │   ├── functions.c
│   │   │   ├── functions.h
│   │   │   ├── replication.c
│   │   │   ├── replication.h
│   │   │   ├── stats.c
│   │   │   ├── stats.h
│   │   │   ├── telemetry.c
│   │   │   ├── telemetry.h
│   │   │   ├── telemetry_metadata.c
│   │   │   └── telemetry_metadata.h
│   │   ├── ts_catalog
│   │   │   ├── CMakeLists.txt
│   │   │   ├── array_utils.c
│   │   │   ├── array_utils.h
│   │   │   ├── catalog.c
│   │   │   ├── catalog.h
│   │   │   ├── chunk_column_stats.c
│   │   │   ├── chunk_column_stats.h
│   │   │   ├── chunk_rewrite.c
│   │   │   ├── chunk_rewrite.h
│   │   │   ├── compression_chunk_size.c
│   │   │   ├── compression_chunk_size.h
│   │   │   ├── compression_settings.c
│   │   │   ├── compression_settings.h
│   │   │   ├── continuous_agg.c
│   │   │   ├── continuous_agg.h
│   │   │   ├── continuous_aggs_watermark.c
│   │   │   ├── continuous_aggs_watermark.h
│   │   │   ├── metadata.c
│   │   │   ├── metadata.h
│   │   │   ├── tablespace.c
│   │   │   └── tablespace.h
│   │   ├── with_clause
│   │   │   ├── CMakeLists.txt
│   │   │   ├── alter_table_with_clause.c
│   │   │   ├── alter_table_with_clause.h
│   │   │   ├── create_materialized_view_with_clause.c
│   │   │   ├── create_materialized_view_with_clause.h
│   │   │   ├── create_table_with_clause.c
│   │   │   ├── create_table_with_clause.h
│   │   │   ├── with_clause_parser.c
│   │   │   └── with_clause_parser.h
│   │   ├── CMakeLists.txt
│   │   ├── README.md
│   │   ├── agg_bookend.c
│   │   ├── annotations.h
│   │   ├── build-defs.cmake
│   │   ├── cache.c
│   │   ├── cache.h
│   │   ├── cache_invalidate.c
│   │   ├── cache_invalidate.h
│   │   ├── chunk.c
│   │   ├── chunk.h
│   │   ├── chunk_adaptive.c
│   │   ├── chunk_adaptive.h
│   │   ├── chunk_constraint.c
│   │   ├── chunk_constraint.h
│   │   ├── chunk_index.c
│   │   ├── chunk_index.h
│   │   ├── chunk_insert_state.c
│   │   ├── chunk_insert_state.h
│   │   ├── chunk_scan.c
│   │   ├── chunk_scan.h
│   │   ├── chunk_tuple_routing.c
│   │   ├── chunk_tuple_routing.h
│   │   ├── config.h.in
│   │   ├── constraint.c
│   │   ├── constraint.h
│   │   ├── copy.c
│   │   ├── copy.h
│   │   ├── cross_module_fn.c
│   │   ├── cross_module_fn.h
│   │   ├── custom_type_cache.c
│   │   ├── custom_type_cache.h
│   │   ├── debug_assert.h
│   │   ├── debug_point.c
│   │   ├── debug_point.h
│   │   ├── dimension.c
│   │   ├── dimension.h
│   │   ├── dimension_slice.c
│   │   ├── dimension_slice.h
│   │   ├── dimension_vector.c
│   │   ├── dimension_vector.h
│   │   ├── error_utils.h
│   │   ├── errors.h
│   │   ├── estimate.c
│   │   ├── estimate.h
│   │   ├── event_trigger.c
│   │   ├── event_trigger.h
│   │   ├── export.h
│   │   ├── expression_utils.c
│   │   ├── expression_utils.h
│   │   ├── extension.c
│   │   ├── extension.h
│   │   ├── extension_constants.c
│   │   ├── extension_constants.h
│   │   ├── extension_utils.c
│   │   ├── foreign_key.c
│   │   ├── foreign_key.h
│   │   ├── func_cache.c
│   │   ├── func_cache.h
│   │   ├── gapfill.c
│   │   ├── gapfill.h
│   │   ├── gitcommit.cmake
│   │   ├── gitcommit.h.in
│   │   ├── guc.c
│   │   ├── guc.h
│   │   ├── histogram.c
│   │   ├── hypercube.c
│   │   ├── hypercube.h
│   │   ├── hypertable.c
│   │   ├── hypertable.h
│   │   ├── hypertable_cache.c
│   │   ├── hypertable_cache.h
│   │   ├── hypertable_restrict_info.c
│   │   ├── hypertable_restrict_info.h
│   │   ├── indexing.c
│   │   ├── indexing.h
│   │   ├── init.c
│   │   ├── jsonb_utils.c
│   │   ├── jsonb_utils.h
│   │   ├── license_guc.c
│   │   ├── license_guc.h
│   │   ├── osm_callbacks.c
│   │   ├── osm_callbacks.h
│   │   ├── partition_chunk.c
│   │   ├── partition_chunk.h
│   │   ├── partitioning.c
│   │   ├── partitioning.h
│   │   ├── process_utility.c
│   │   ├── process_utility.h
│   │   ├── scan_iterator.c
│   │   ├── scan_iterator.h
│   │   ├── scanner.c
│   │   ├── scanner.h
│   │   ├── sort_transform.c
│   │   ├── sort_transform.h
│   │   ├── subspace_store.README.md
│   │   ├── subspace_store.c
│   │   ├── subspace_store.h
│   │   ├── time_bucket.c
│   │   ├── time_bucket.h
│   │   ├── time_utils.c
│   │   ├── time_utils.h
│   │   ├── timezones.c
│   │   ├── timezones.h
│   │   ├── trigger.c
│   │   ├── trigger.h
│   │   ├── tss_callbacks.c
│   │   ├── tss_callbacks.h
│   │   ├── utils.c
│   │   ├── utils.h
│   │   ├── uuid.c
│   │   ├── uuid.h
│   │   ├── version.c
│   │   └── version.h
│   ├── test
│   │   ├── expected
│   │   │   ├── agg_bookends-15.out
│   │   │   ├── agg_bookends-16.out
│   │   │   ├── agg_bookends-17.out
│   │   │   ├── agg_bookends-18.out
│   │   │   ├── alter.out
│   │   │   ├── alternate_users.out
│   │   │   ├── append-15.out
│   │   │   ├── append-16.out
│   │   │   ├── append-17.out
│   │   │   ├── append-18.out
│   │   │   ├── baserel_cache.out
│   │   │   ├── bgw_launcher.out
│   │   │   ├── c_unit_tests.out
│   │   │   ├── catalog_corruption.out
│   │   │   ├── chunk_adaptive.out
│   │   │   ├── chunk_merge.out
│   │   │   ├── chunk_utils.out
│   │   │   ├── chunks.out
│   │   │   ├── cluster.out
│   │   │   ├── constraint.out
│   │   │   ├── copy.out
│   │   │   ├── copy_memory_usage.out
│   │   │   ├── copy_where.out
│   │   │   ├── create_chunks.out
│   │   │   ├── create_hypertable.out
│   │   │   ├── create_table.out
│   │   │   ├── create_table_with.out
│   │   │   ├── cursor.out
│   │   │   ├── custom_type.out
│   │   │   ├── ddl.out
│   │   │   ├── ddl_errors.out
│   │   │   ├── ddl_extra.out
│   │   │   ├── debug_utils.out
│   │   │   ├── delete.out
│   │   │   ├── drop_extension.out
│   │   │   ├── drop_hypertable.out
│   │   │   ├── drop_owned-15.out
│   │   │   ├── drop_owned-16.out
│   │   │   ├── drop_owned-17.out
│   │   │   ├── drop_owned-18.out
│   │   │   ├── drop_rename_hypertable.out
│   │   │   ├── drop_schema.out
│   │   │   ├── dump_meta.out
│   │   │   ├── extension_scripts.out
│   │   │   ├── generated_as_identity.out
│   │   │   ├── grant_hypertable-15.out
│   │   │   ├── grant_hypertable-16.out
│   │   │   ├── grant_hypertable-17.out
│   │   │   ├── grant_hypertable-18.out
│   │   │   ├── hash.out
│   │   │   ├── histogram_test-15.out
│   │   │   ├── histogram_test-16.out
│   │   │   ├── histogram_test-17.out
│   │   │   ├── histogram_test-18.out
│   │   │   ├── index.out
│   │   │   ├── information_views.out
│   │   │   ├── insert-15.out
│   │   │   ├── insert-16.out
│   │   │   ├── insert-17.out
│   │   │   ├── insert-18.out
│   │   │   ├── insert_many.out
│   │   │   ├── insert_returning.out
│   │   │   ├── insert_single.out
│   │   │   ├── lateral.out
│   │   │   ├── license.out
│   │   │   ├── loader-oss.out
│   │   │   ├── loader-tsl.out
│   │   │   ├── merge.out
│   │   │   ├── metadata.out
│   │   │   ├── multi_transaction_index.out
│   │   │   ├── net.out
│   │   │   ├── null_exclusion-15.out
│   │   │   ├── null_exclusion-16.out
│   │   │   ├── null_exclusion-17.out
│   │   │   ├── null_exclusion-18.out
│   │   │   ├── parallel-15.out
│   │   │   ├── parallel-16.out
│   │   │   ├── parallel-17.out
│   │   │   ├── parallel-18.out
│   │   │   ├── partition.out
│   │   │   ├── partitioned_hypertable.out
│   │   │   ├── partitioning.out
│   │   │   ├── partitionwise-15.out
│   │   │   ├── partitionwise-16.out
│   │   │   ├── partitionwise-17.out
│   │   │   ├── partitionwise-18.out
│   │   │   ├── partitionwise.out
│   │   │   ├── pg_dump.out
│   │   │   ├── pg_dump_unprivileged.out
│   │   │   ├── pg_join.out
│   │   │   ├── plain.out
│   │   │   ├── plan_expand_hypertable-15.out
│   │   │   ├── plan_expand_hypertable-16.out
│   │   │   ├── plan_expand_hypertable-17.out
│   │   │   ├── plan_expand_hypertable-18.out
│   │   │   ├── plan_hashagg-15.out
│   │   │   ├── plan_hashagg-16.out
│   │   │   ├── plan_hashagg-17.out
│   │   │   ├── plan_hashagg-18.out
│   │   │   ├── plan_hypertable_inline.out
│   │   │   ├── plan_ordered_append-15.out
│   │   │   ├── plan_ordered_append-16.out
│   │   │   ├── plan_ordered_append-17.out
│   │   │   ├── plan_ordered_append-18.out
│   │   │   ├── query.out
│   │   │   ├── relocate_extension.out
│   │   │   ├── reloptions.out
│   │   │   ├── repair.out
│   │   │   ├── rowsecurity-15.out
│   │   │   ├── rowsecurity-16.out
│   │   │   ├── rowsecurity-17.out
│   │   │   ├── rowsecurity-18.out
│   │   │   ├── size_utils.out
│   │   │   ├── sort_optimization.out
│   │   │   ├── sql_query.out
│   │   │   ├── symbol_conflict.out
│   │   │   ├── tableam.out
│   │   │   ├── tableam_alter.out
│   │   │   ├── tableam_alter_defaults.out
│   │   │   ├── tablespace.out
│   │   │   ├── telemetry.out
│   │   │   ├── test_tss_callbacks.out
│   │   │   ├── test_utils.out
│   │   │   ├── timestamp-15.out
│   │   │   ├── timestamp-16.out
│   │   │   ├── timestamp-17.out
│   │   │   ├── timestamp-18.out
│   │   │   ├── triggers.out
│   │   │   ├── truncate.out
│   │   │   ├── trusted_extension.out
│   │   │   ├── ts_merge-15.out
│   │   │   ├── ts_merge-16.out
│   │   │   ├── ts_merge-17.out
│   │   │   ├── ts_merge-18.out
│   │   │   ├── update.out
│   │   │   ├── upsert.out
│   │   │   ├── util.out
│   │   │   ├── uuid.out
│   │   │   ├── vacuum.out
│   │   │   ├── vacuum_parallel.out
│   │   │   └── version.out
│   │   ├── isolation
│   │   │   ├── expected
│   │   │   ├── specs
│   │   │   └── CMakeLists.txt
│   │   ├── perl
│   │   │   ├── CMakeLists.txt
│   │   │   ├── README.md
│   │   │   └── TimescaleNode.pm
│   │   ├── pgtest
│   │   │   ├── CMakeLists.txt
│   │   │   └── README.md
│   │   ├── sql
│   │   │   ├── data
│   │   │   ├── include
│   │   │   ├── loader
│   │   │   ├── updates
│   │   │   ├── utils
│   │   │   ├── .gitignore
│   │   │   ├── CMakeLists.txt
│   │   │   ├── agg_bookends.sql.in
│   │   │   ├── alter.sql
│   │   │   ├── alternate_users.sql
│   │   │   ├── append.sql.in
│   │   │   ├── baserel_cache.sql
│   │   │   ├── bgw_launcher.sql
│   │   │   ├── c_unit_tests.sql
│   │   │   ├── catalog_corruption.sql
│   │   │   ├── chunk_adaptive.sql
│   │   │   ├── chunk_utils.sql
│   │   │   ├── chunks.sql
│   │   │   ├── cluster.sql
│   │   │   ├── constraint.sql
│   │   │   ├── copy.sql
│   │   │   ├── copy_memory_usage.sql
│   │   │   ├── copy_where.sql
│   │   │   ├── create_chunks.sql
│   │   │   ├── create_hypertable.sql
│   │   │   ├── create_table.sql
│   │   │   ├── create_table_with.sql
│   │   │   ├── cursor.sql
│   │   │   ├── custom_type.sql
│   │   │   ├── ddl.sql
│   │   │   ├── ddl_errors.sql
│   │   │   ├── ddl_extra.sql
│   │   │   ├── debug_utils.sql
│   │   │   ├── delete.sql
│   │   │   ├── drop_extension.sql
│   │   │   ├── drop_hypertable.sql
│   │   │   ├── drop_owned.sql.in
│   │   │   ├── drop_rename_hypertable.sql
│   │   │   ├── drop_schema.sql
│   │   │   ├── dump_meta.sql
│   │   │   ├── extension_scripts.sql
│   │   │   ├── generated_as_identity.sql
│   │   │   ├── grant_hypertable.sql.in
│   │   │   ├── hash.sql
│   │   │   ├── histogram_test.sql.in
│   │   │   ├── index.sql
│   │   │   ├── information_views.sql
│   │   │   ├── insert.sql.in
│   │   │   ├── insert_many.sql
│   │   │   ├── insert_returning.sql
│   │   │   ├── insert_single.sql
│   │   │   ├── lateral.sql
│   │   │   ├── license.sql
│   │   │   ├── loader.sql.in
│   │   │   ├── merge.sql
│   │   │   ├── metadata.sql
│   │   │   ├── multi_transaction_index.sql
│   │   │   ├── net.sql
│   │   │   ├── null_exclusion.sql.in
│   │   │   ├── parallel.sql.in
│   │   │   ├── partition.sql
│   │   │   ├── partitioned_hypertable.sql
│   │   │   ├── partitioning.sql
│   │   │   ├── partitionwise.sql.in
│   │   │   ├── pg_dump.sql
│   │   │   ├── pg_dump_unprivileged.sql
│   │   │   ├── pg_join.sql
│   │   │   ├── plain.sql
│   │   │   ├── plan_expand_hypertable.sql.in
│   │   │   ├── plan_hashagg.sql.in
│   │   │   ├── plan_hypertable_inline.sql
│   │   │   ├── plan_ordered_append.sql.in
│   │   │   ├── query.sql
│   │   │   ├── relocate_extension.sql
│   │   │   ├── reloptions.sql
│   │   │   ├── repair.sql
│   │   │   ├── rowsecurity.sql.in
│   │   │   ├── size_utils.sql
│   │   │   ├── sort_optimization.sql
│   │   │   ├── sql_query.sql
│   │   │   ├── symbol_conflict.sql
│   │   │   ├── tableam.sql
│   │   │   ├── tableam_alter.sql
│   │   │   ├── tableam_alter_defaults.sql
│   │   │   ├── tablespace.sql
│   │   │   ├── telemetry.sql
│   │   │   ├── test_tss_callbacks.sql
│   │   │   ├── test_utils.sql
│   │   │   ├── timestamp.sql.in
│   │   │   ├── triggers.sql
│   │   │   ├── truncate.sql
│   │   │   ├── trusted_extension.sql
│   │   │   ├── ts_merge.sql.in
│   │   │   ├── update.sql
│   │   │   ├── upsert.sql
│   │   │   ├── util.sql
│   │   │   ├── uuid.sql
│   │   │   ├── vacuum.sql
│   │   │   ├── vacuum_parallel.sql
│   │   │   └── version.sql
│   │   ├── src
│   │   │   ├── bgw
│   │   │   ├── loader
│   │   │   ├── net
│   │   │   ├── telemetry
│   │   │   ├── CMakeLists.txt
│   │   │   ├── adt_tests.c
│   │   │   ├── metadata.c
│   │   │   ├── symbol_conflict.c
│   │   │   ├── test_scanner.c
│   │   │   ├── test_time_to_internal.c
│   │   │   ├── test_time_utils.c
│   │   │   ├── test_tss_callbacks.c
│   │   │   ├── test_utils.c
│   │   │   ├── test_utils.h
│   │   │   └── test_with_clause_parser.c
│   │   ├── t
│   │   │   ├── 001_replication_telemetry.pl
│   │   │   └── CMakeLists.txt
│   │   ├── .gitignore
│   │   ├── CMakeLists.txt
│   │   ├── README.md
│   │   ├── ci_rerun.sh
│   │   ├── pg_prove.sh
│   │   ├── pg_regress.sh
│   │   ├── pgpass.conf.in
│   │   ├── pgtest.conf.in
│   │   ├── postgres-asan-instrumentation-PG18GE.patch
│   │   ├── postgres-asan-instrumentation.patch
│   │   ├── postgresql.conf.in
│   │   ├── runner.sh
│   │   ├── runner_cleanup_output.sh
│   │   ├── runner_isolation.sh
│   │   ├── runner_shared.sh
│   │   └── test-defs.cmake
│   ├── tsl
│   │   ├── src
│   │   │   ├── bgw_policy
│   │   │   ├── compression
│   │   │   ├── continuous_aggs
│   │   │   ├── import
│   │   │   ├── nodes
│   │   │   ├── CMakeLists.txt
│   │   │   ├── README.module.md
│   │   │   ├── build-defs.cmake
│   │   │   ├── chunk.c
│   │   │   ├── chunk.h
│   │   │   ├── chunk_api.c
│   │   │   ├── chunk_api.h
│   │   │   ├── chunk_merge.c
│   │   │   ├── chunk_split.c
│   │   │   ├── chunkwise_agg.c
│   │   │   ├── chunkwise_agg.h
│   │   │   ├── init.c
│   │   │   ├── planner.c
│   │   │   ├── planner.h
│   │   │   ├── process_utility.c
│   │   │   ├── process_utility.h
│   │   │   ├── reorder.c
│   │   │   └── reorder.h
│   │   ├── test
│   │   │   ├── expected
│   │   │   ├── fuzzing
│   │   │   ├── isolation
│   │   │   ├── shared
│   │   │   ├── sql
│   │   │   ├── src
│   │   │   ├── t
│   │   │   ├── .gitignore
│   │   │   ├── CMakeLists.txt
│   │   │   └── postgresql.conf.in
│   │   ├── CMakeLists.txt
│   │   ├── LICENSE-TIMESCALE
│   │   └── README.md
│   ├── .clang-format
│   ├── .codecov.yml
│   ├── .dir-locals.el
│   ├── .editorconfig
│   ├── .git-blame-ignore-revs
│   ├── .gitignore
│   ├── .perltidyrc
│   ├── .pull-review
│   ├── .yamllint.yaml
│   ├── CHANGELOG.md
│   ├── CMakeLists.txt
│   ├── CONTRIBUTING.md
│   ├── LICENSE
│   ├── LICENSE-APACHE
│   ├── NOTICE
│   ├── README.md
│   ├── SECURITY.md
│   ├── bootstrap
│   ├── bootstrap.bat
│   ├── timescaledb.control.in
│   └── version.config
└── README.md

171 directories, 1319 files
```
