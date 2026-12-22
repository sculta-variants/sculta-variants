.PHONY: fmt clippy test check check-local check-map check-handoff check-matrix bench-gate1 bench-gate1-panel-init bench-gate2 bench-gate2-panel-init sync-site status

fmt:
	cd sculta-core && cargo fmt --all -- --check
	cd sculta-doc && cargo fmt --all -- --check
	cd sculta-2d && cargo fmt --all -- --check

clippy:
	cd sculta-core && cargo clippy --locked --workspace --all-targets -- -D warnings
	cd sculta-core && cargo clippy --locked --workspace --target wasm32-unknown-unknown --no-default-features -- -D warnings
	cd sculta-doc && cargo clippy --locked --all-targets -- -D warnings
	cd sculta-2d && cargo clippy --locked --workspace --all-targets -- -D warnings
	cd sculta-2d && cargo clippy --locked -p sculta-2d --no-default-features --features cli --all-targets -- -D warnings
	cd sculta-2d && cargo clippy --locked --workspace --target wasm32-unknown-unknown --no-default-features -- -D warnings

test:
	cd sculta-core && cargo test --locked --workspace
	cd sculta-core && cargo test --locked --workspace --no-default-features
	cd sculta-doc && cargo test --locked
	cd sculta-2d && cargo test --locked --workspace
	cd sculta-2d && cargo test --locked --workspace --no-default-features
	cd sculta-bench && python3 -m unittest discover -s tests -v

check-map:
	python3 scripts/query_language_map.py audit-power
	python3 -m unittest discover -s scripts -p "test_*.py" -v

check-handoff:
	cd sculta-2d && cargo build --locked -p sculta-2d --features cli
	cd sculta-doc && cargo build --locked
	python3 scripts/check_2d_to_doc_handoff.py \
		--sculta-2d-bin sculta-2d/target/debug/sculta-2d \
		--sculta-doc-bin sculta-doc/target/debug/sculta-doc

check: fmt clippy test check-map check-handoff

check-local: fmt
	cd sculta-core && cargo clippy --locked --workspace --all-targets -- -D warnings
	cd sculta-core && cargo test --locked --workspace
	cd sculta-core && cargo test --locked --workspace --no-default-features
	cd sculta-core && cargo clippy --locked --workspace --target wasm32-unknown-unknown --no-default-features -- -D warnings
	tmp_lock=$$(mktemp); cp sculta-doc/Cargo.lock "$$tmp_lock"; \
	trap 'cp "$$tmp_lock" sculta-doc/Cargo.lock && rm -f "$$tmp_lock"' EXIT; \
	(cd sculta-doc && cargo clippy --config ../.cargo/local-patch.toml --all-targets -- -D warnings && cargo --config ../.cargo/local-patch.toml test && cargo --config ../.cargo/local-patch.toml build)
	tmp_lock2d=$$(mktemp); cp sculta-2d/Cargo.lock "$$tmp_lock2d"; \
	trap 'cp "$$tmp_lock2d" sculta-2d/Cargo.lock && rm -f "$$tmp_lock2d"' EXIT; \
	(cd sculta-2d && cargo clippy --config ../.cargo/local-patch.toml --workspace --all-targets -- -D warnings && cargo clippy --config ../.cargo/local-patch.toml -p sculta-2d --no-default-features --features cli --all-targets -- -D warnings && cargo --config ../.cargo/local-patch.toml test --workspace && cargo --config ../.cargo/local-patch.toml test --workspace --no-default-features && cargo clippy --config ../.cargo/local-patch.toml --workspace --target wasm32-unknown-unknown --no-default-features -- -D warnings && cargo --config ../.cargo/local-patch.toml build -p sculta-2d --features cli)
	cd sculta-bench && python3 -m unittest discover -s tests -v
	python3 scripts/query_language_map.py audit-power
	python3 -m unittest discover -s scripts -p "test_*.py" -v
	python3 scripts/check_2d_to_doc_handoff.py \
		--sculta-2d-bin sculta-2d/target/debug/sculta-2d \
		--sculta-doc-bin sculta-doc/target/debug/sculta-doc

bench-gate1:
	cd sculta-doc && cargo build --locked --release
	cd sculta-bench && python3 runners/gate1_bench.py --sculta-bin ../sculta-doc/target/release/sculta-doc --out results/gate1_doc_20_report.json
	cd sculta-bench && ../sculta-doc/target/release/sculta-doc bench suites/gate1_doc_20.json --out results/sculta_doc_bench.json

check-matrix:
	cd sculta-doc && cargo build --locked --release
	cd sculta-bench && python3 runners/gate1_matrix.py --sculta-bin ../sculta-doc/target/release/sculta-doc

bench-gate1-panel-init:
	cd sculta-bench && python3 runners/gate1_agent_panel.py init --subset stratified-8 --out runs/gate1_panel/manifest.json

bench-gate2:
	cd sculta-2d && cargo build --locked --release -p sculta-2d --features cli
	cd sculta-bench && python3 runners/gate2_bench.py --sculta-bin ../sculta-2d/target/release/sculta-2d --out results/gate2_2d_25_report.json

bench-gate2-panel-init:
	cd sculta-bench && python3 runners/gate2_agent_panel.py init --subset stratified-10 --out runs/gate2_panel/manifest.json

sync-site:
	python3 scripts/sync_site_data.py --out site/data/status.json

status:
	git status
	git submodule status
