# Provider Roadmap

## First Release

Use Edge TTS by default. It is free, suitable for high-volume generation, and already supported by `spetoppt-g1`.

## Optional Future TTS Providers

Commercial providers such as Doubao may be added behind a provider interface. They must not block the Edge TTS path.

## Future Render Providers

First release render provider: `spetoppt-g1`.

Future render provider: `huashu-design` deck renderer. Keep the upstream page-record contract stable so renderer replacement does not change core user input.
