{
  description = "Sculta Variants — Closed-World Agent Synthesis Suite";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      systems = [ "aarch64-darwin" "x86_64-darwin" "x86_64-linux" "aarch64-linux" ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f system nixpkgs.legacyPackages.${system});
    in
    {
      devShells = forAllSystems (system: pkgs:
        let
          isDarwin = pkgs.stdenv.hostPlatform.isDarwin;
          isLinux = pkgs.stdenv.hostPlatform.isLinux;
          pythonEnv = pkgs.python313.withPackages (ps: [ ps.ezdxf ]);
        in
        {
          default = pkgs.mkShell {
            name = "sculta-variants-dev";

            packages = with pkgs; [
              # Rust toolchain
              rustc
              cargo
              clippy
              rustfmt
              rust-analyzer
              cargo-nextest

              # Build & CLI tools
              pkg-config
              git
              ripgrep
              jq

              # Benchmark & Gate 1 independent oracle tools
              hyperfine
              poppler-utils
              pythonEnv
              uv

              # Gate 2 external oracle & baseline tools
              resvg
              d2
              graphviz
            ] ++ pkgs.lib.optionals isLinux (with pkgs; [
              fontconfig
              freetype
              openssl
            ]);

            shellHook = ''
              export UV_PYTHON="${pythonEnv}/bin/python3"
              export UV_PYTHON_DOWNLOADS=never
            '' + pkgs.lib.optionalString isDarwin ''
              export CARGO_HTTP_MULTIPLEXING=false
            '';
          };
        });
    };
}
