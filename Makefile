.PHONY: fmt clippy test check check-local status

fmt:
	cd sculta-core && cargo fmt --all -- --check
	cd sculta-doc && cargo fmt --all -- --check

clippy:
	cd sculta-core && cargo clippy --locked --workspace --all-targets -- -D warnings
	cd sculta-doc && cargo clippy --locked --all-targets -- -D warnings

test:
	cd sculta-core && cargo test --locked --workspace
	cd sculta-doc && cargo test --locked
	cd sculta-bench && python3 -m unittest discover -s tests -v

check: fmt clippy test

check-local: fmt
	cd sculta-core && cargo clippy --locked --workspace --all-targets -- -D warnings
	cd sculta-core && cargo test --locked --workspace
	tmp_lock=$$(mktemp); cp sculta-doc/Cargo.lock "$$tmp_lock"; \
	trap 'cp "$$tmp_lock" sculta-doc/Cargo.lock && rm -f "$$tmp_lock"' EXIT; \
	(cd sculta-doc && cargo --config ../.cargo/local-patch.toml clippy --all-targets -- -D warnings && cargo --config ../.cargo/local-patch.toml test)
	cd sculta-bench && python3 -m unittest discover -s tests -v

status:
	git status
	git submodule status
