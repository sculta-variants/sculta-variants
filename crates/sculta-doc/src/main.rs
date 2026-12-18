//! CLI entrypoint for `sculta-doc`.

use sculta_doc::{TOOL_NAME, mcp::ExitCode, usage};

fn run() -> ExitCode {
    let mut args = std::env::args().skip(1);
    match args.next().as_deref() {
        Some("-h" | "--help") => {
            println!("{}", usage());
            ExitCode::Success
        }
        Some("-V" | "--version") => {
            println!("{TOOL_NAME} {}", env!("CARGO_PKG_VERSION"));
            ExitCode::Success
        }
        Some(other) => {
            eprintln!(
                "{TOOL_NAME}: subcommand `{other}` is not yet implemented (Stage 1 Week 1).\n\n{}",
                usage()
            );
            ExitCode::CliIoError
        }
        None => {
            eprintln!(
                "{TOOL_NAME}: no subcommand provided (subcommands start in Stage 1 Week 1).\n\n{}",
                usage()
            );
            ExitCode::CliIoError
        }
    }
}

fn main() -> std::process::ExitCode {
    run().into()
}
