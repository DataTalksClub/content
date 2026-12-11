.PHONY: sync validate validate-importer validate-removals validate-repairs validate-editorial-overlay validate-source-correction verify-source attest attest-source-correction article-faq-report article-faq-apply podcast-summaries test lint format-check check

sync:
	uv sync --frozen

validate:
	uv run python scripts/validate_content.py

# Check the committed content with the website's content importers, as the
# production content sync runs them: what they refuse fails here first.  Needs
# the network.  ARGS="--ref main" checks with the website's main branch instead
# of the commit production serves.
validate-importer:
	uv run --frozen python scripts/validate_importer.py $(ARGS)

validate-removals:
	uv run python -m scripts.removal_manifest

validate-repairs:
	uv run python -m scripts.repair_manifest

validate-editorial-overlay:
	uv run python -m scripts.editorial_overlay

validate-source-correction:
	uv run python -m scripts.source_correction

verify-source:
	@test -n "$(SOURCE)" || (echo "SOURCE is required" && exit 2)
	uv run python -m scripts.verify_migration "$(SOURCE)"

attest:
	@test -n "$(COMMIT)" || (echo "COMMIT is required" && exit 2)
	@test -n "$(OUTPUT)" || (echo "OUTPUT is required" && exit 2)
	uv run python -m scripts.repair_manifest \
		--attest-commit "$(COMMIT)" \
		--attestation-output "$(OUTPUT)"

attest-source-correction:
	@test -n "$(COMMIT)" || (echo "COMMIT is required" && exit 2)
	@test -n "$(OUTPUT)" || (echo "OUTPUT is required" && exit 2)
	uv run python -m scripts.source_correction \
		--attest-commit "$(COMMIT)" \
		--attestation-output "$(OUTPUT)"

article-faq-report:
	@test -n "$(LEGACY_ROOT)" || (echo "LEGACY_ROOT is required" && exit 2)
	uv run python -m scripts.article_faq_migration --legacy-root "$(LEGACY_ROOT)"

article-faq-apply:
	@test -n "$(LEGACY_ROOT)" || (echo "LEGACY_ROOT is required" && exit 2)
	uv run python -m scripts.article_faq_migration --legacy-root "$(LEGACY_ROOT)" --apply

# Draft episode summaries from transcripts with Claude, e.g.
#   make podcast-summaries ARGS="--latest 5"
podcast-summaries:
	@test -n "$(ARGS)" || (echo 'ARGS is required, e.g. ARGS="--latest 5"' && exit 2)
	uv run --with anthropic python -m scripts.podcast_summaries $(ARGS)

test:
	uv run pytest

lint:
	uv run ruff check .

format-check:
	uv run ruff format --check .

check: validate validate-removals validate-repairs validate-editorial-overlay validate-source-correction test lint format-check
