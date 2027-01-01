# Blowndotnet Home Assistant Apps

Apps for Home Assistant, maintained by [Jon Lusky][jlusky]. These are unofficial
community apps. They are not affiliated with or endorsed by Home Assistant, or
by the projects that they package.

## Installation

You need an installation type that supports apps, such as Home Assistant OS.

[![Add this repository to your Home Assistant instance.][add-badge]][add]

Or add it by hand: in Home Assistant, open the app store, choose
**Repositories** from the menu, and add this address:

```text
https://github.com/blowndotnet/ha-apps
```

## Apps

### Coder VS code-server

Runs [code-server][code-server], a Visual Studio Code experience in the Home
Assistant frontend.

- **Coder VS code-server** is the stable version. It appears here with its first
  release, 8.0.0.
- **Coder VS code-server (edge)** is built from the latest development version,
  and may not work at all. Home Assistant treats it as a separate app, with its
  own settings and extensions.

Documentation, source code and issues are in [its own repository][app].

## How updates get here

The [Update apps][update] workflow looks for new versions every hour, and GitHub
can start it hours late. It commits each new version straight to `main`, which
offers the update to users. To check sooner, run the workflow by hand.

Nothing needs approval here, as that happens in the app's own repository. To
withdraw a version, revert or fix it there and publish a new one.

Don't edit the app folders here, as the next update would overwrite the change.
`scripts/update_app.py` writes them from the app's own repository.

## License

[MIT](LICENSE)

[add-badge]: https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg
[add]: https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fblowndotnet%2Fha-apps
[app]: https://github.com/blowndotnet/app-code-server
[code-server]: https://github.com/coder/code-server
[jlusky]: https://github.com/jlusky
[update]: https://github.com/blowndotnet/ha-apps/actions/workflows/update.yaml
