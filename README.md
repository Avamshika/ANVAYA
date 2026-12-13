# ANVAYA (अन्वय)

ANVAYA is a planned hybrid offline/online, voice-controlled assistant for Windows desktops. Its wake phrase is **“Hey Anvaya.”** The project is being developed incrementally, with a preference for free and open-source tools and no required paid services.

## Project goals

- Continuously listen locally for the wake phrase.
- Recognize speech and speak responses offline.
- Handle basic computer commands locally, including when offline.
- Optionally use an online language model for advanced reasoning.
- Require confirmation for sensitive computer actions.

## Architecture

The codebase is divided by responsibility so that local voice and command handling can work independently of the optional online service:

- `app/` — application startup, configuration, and lifecycle.
- `audio/` — microphone input and audio playback adapters.
- `wakeword/` — local wake phrase detection.
- `speech/` — speech recognition and speech output adapters.
- `assistant/` — conversation flow and intent routing.
- `commands/` — offline computer command definitions and handlers.
- `tools/windows/` — Windows-specific desktop integration.
- `tools/online/` — optional online reasoning integrations.
- `security/` — action policy, confirmation, and audit logging.
- `ui/` — status and confirmation interface.
- `tests/` — automated checks as the project grows.
- `docs/` — design notes and development documentation.

The intended target is Windows. Ubuntu on WSL2 is the development environment; Windows-specific microphone and desktop integration will need validation in a Windows-native runtime. Sensitive actions should pass through the security policy and confirmation layer rather than being executed directly from model output.

## Development environment

The project targets Python 3.12 for broad compatibility with speech and audio packages. Keep its virtual environment in `.venv/` at the project root. Do not replace Ubuntu's system Python. Setup instructions will be added once the isolated interpreter and environment are established.

No application dependencies are selected or installed yet.
